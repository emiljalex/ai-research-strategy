"""Verify a private 0.3.0 portable bundle from fresh extraction."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile


def checksum(content):
    return sha256(content).hexdigest()


def invoke(root, *args):
    process = subprocess.run([sys.executable, *args], cwd=root, check=True, text=True, capture_output=True,
                             env=os.environ | {"PYTHONDONTWRITEBYTECODE": "1"}, timeout=60)
    return (process.stdout + process.stderr).strip().splitlines()[-8:]


def verify(bundle, distribution):
    receipt = {"archive": bundle.name, "sha256": checksum(bundle.read_bytes())}
    with TemporaryDirectory(prefix="rsl-release-verification-") as directory:
        root = Path(directory) / "ai-research-skills"
        with ZipFile(bundle) as archive:
            members = archive.namelist()
            for item in members:
                parts = item.split("/")
                if parts[0] != root.name or any(part in {"", ".", ".."} for part in parts):
                    raise ValueError("bundle contains an invalid member path")
            if len(members) != len(set(members)) or archive.testzip():
                raise ValueError("bundle failed ZIP validation")
            archive.extractall(directory)
        manifest = dict((name, digest) for digest, name in (
            row.split("  ", 1) for row in (root / "MANIFEST.sha256").read_text().splitlines()))
        if set(manifest) != {member.split("/", 1)[1] for member in members} - {"MANIFEST.sha256"}:
            raise ValueError("portable manifest does not cover exactly the payload")
        if any(checksum((root / name).read_bytes()) != value for name, value in manifest.items()):
            raise ValueError("portable manifest digest mismatch")
        receipt["manifest_members"] = len(manifest)
        receipt["checks"] = {
            "version": invoke(root, "-m", "research_skills", "--version"),
            "regression": invoke(root, "-m", "unittest", "discover", "-s", "evals"),
            "handbook": invoke(root, "tools/evaluate.py", "acceptance"),
            "historical_held_out": invoke(root, "tools/evaluate.py", "held-out"),
            "historical_advanced": invoke(root, "tools/advanced_eval.py", "runtime", "--output", str(Path(directory) / "advanced.json")),
            "expansion_advanced": invoke(root, "tools/advanced_eval.py", "--suite", "expansion", "runtime", "--output", str(Path(directory) / "expansion.json")),
            "demos": invoke(root, "tools/run_expansion_demos.py", "--verify"),
            "codex_project_install": invoke(root, "tools/package.py", "install", "--host", "codex"),
            "claude_code_project_install": invoke(root, "tools/package.py", "install", "--host", "claude-code"),
            "individual_zips": invoke(root, "tools/distribute.py", "verify", str(distribution)),
        }
        examples = sorted((root / "skills").glob("*/assets/example.json"))
        if len(examples) != 36:
            raise ValueError("every package requires a runnable example")
        for example in examples:
            code = f"R{example.parents[1].name.split('-')[1]}"
            invoke(root, "-m", "research_skills", "run", code, str(example))
        receipt["checks"]["skill_examples"] = len(examples)
        reexport = Path(directory) / "reexport.zip"
        invoke(root, "tools/package.py", "export", str(reexport))
        if checksum(reexport.read_bytes()) != receipt["sha256"]:
            raise ValueError("clean rebuild differs from the original archive")
        receipt["clean_reexport_matches"] = True
    return receipt


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("--distribution", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        report = verify(args.package.resolve(), args.distribution.resolve())
        args.output.write_text(json.dumps(report, indent=2) + "\n")
        print(f'{report["manifest_members"]} portable payload members verified')
    except subprocess.CalledProcessError as error:
        parser.exit(2, error.stdout + error.stderr)
    except (ValueError, OSError) as error:
        parser.exit(2, f"{error}\n")
