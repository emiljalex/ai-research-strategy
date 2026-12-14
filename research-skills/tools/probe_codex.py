"""Check local skill discovery using the Codex app-server, without starting a turn."""

import argparse
import json
from pathlib import Path
from queue import Empty, Queue
import subprocess
from threading import Thread

from package import ROOT, packages


def probe():
    version = subprocess.run(["codex", "--version"], check=True, text=True, capture_output=True,
                             timeout=5).stdout.strip()
    request = {"id": 2, "method": "skills/list",
               "params": {"cwds": [str(ROOT)], "forceReload": True}}
    source_names = {path.name for path in packages()}
    found = set()
    denied = None
    queue = Queue()
    process = subprocess.Popen(["codex", "app-server", "--listen", "stdio://"], cwd=ROOT,
                               stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, text=True, bufsize=1)
    def receive():
        for line in process.stdout:
            queue.put(line)
        queue.put(None)

    reader = Thread(target=receive, daemon=True)
    reader.start()

    def send(message):
        process.stdin.write(json.dumps(message) + "\n")
        process.stdin.flush()

    try:
        send({"id": 1, "method": "initialize",
              "params": {"clientInfo": {"name": "research-skills-discovery-check", "version": "0.1.0"}}})
        for _ in range(24):
            line = queue.get(timeout=5)
            if line is None:
                error_lines = process.stderr.read().splitlines()
                detail = error_lines[-1] if error_lines else "no RPC response before process exit"
                denied = {"message": detail}
                break
            incoming = json.loads(line)
            if incoming.get("id") == 1:
                if "error" in incoming:
                    denied = incoming["error"]
                    break
                send({"method": "initialized", "params": {}})
                send(request)
            if incoming.get("id") == 2:
                if "error" in incoming:
                    denied = incoming["error"]
                    break
                for entry in incoming["result"]["data"]:
                    for item in entry["skills"]:
                        name = item["name"]
                        if name in source_names and item.get("enabled", True):
                            path = Path(item["path"]).resolve()
                            if path.is_relative_to(ROOT / "skills"):
                                found.add(name)
                break
    except BrokenPipeError:
        denied = {"message": "app-server exited before accepting the request"}
    except Empty:
        denied = {"message": "no local skills/list response within the tool window"}
    finally:
        if process.poll() is None:
            process.terminate()
        try:
            process.wait(timeout=3)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=3)
        reader.join(timeout=1)
    return {"host": version, "operation": "skills/list", "model_requested": False,
            "discovered": sorted(found), "missing": sorted(source_names - found), "error": denied}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = probe()
    output = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(output, encoding="utf-8")
    print(output, end="")
    return int(bool(result["missing"] or result["error"]))


if __name__ == "__main__":
    raise SystemExit(main())
