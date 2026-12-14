"""Build and verify per-skill portable packages and a public-safe catalog."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from package import ROOT, packages

HOSTS = {
    "codex": {"structure": "agent_skills", "install_path": ".agents/skills", "host_installation": "collection_discovered", "companion": "requires_full_collection"},
    "claude_code": {"structure": "agent_skills", "install_path": ".claude/skills", "host_installation": "local_links_verified", "companion": "requires_full_collection"},
    "claude": {"structure": "folder_zip", "host_installation": "untested", "companion": "not_bundled"},
    "chatgpt": {"structure": "folder_zip", "host_installation": "untested", "companion": "not_bundled"},
}


def _export_package(folder, destination):
    contents = {}
    for path in sorted(folder.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"linked file in {folder.name}")
        relative = path.relative_to(folder)
        if path.is_file() and not any(part.startswith(".") or part == "__pycache__" for part in relative.parts):
            contents[f"{folder.name}/{relative.as_posix()}"] = path.read_bytes()
    with ZipFile(destination, "x", compression=ZIP_DEFLATED) as archive:
        for name, raw in contents.items():
            entry = ZipInfo(name, (2026, 12, 13, 0, 0, 0))
            entry.compress_type = ZIP_DEFLATED
            archive.writestr(entry, raw)


def build(directory, catalog):
    registry = {row["slug"]: row for row in json.loads((ROOT / "catalog/skills.json").read_text())
                if row["implementation"]}
    directory.mkdir(parents=True, exist_ok=True)
    entries = []
    for folder in packages():
        row = registry[folder.name]
        version = row["implementation_version"]
        description = re.search(r"^description:\s*([^\n]+)", (folder / "SKILL.md").read_text(), re.M)[1]
        if description[:1] in ('"', "'") and description[-1:] == description[:1]:
            description = description[1:-1]
        name = f"{folder.name}-{version}.zip"
        archive = directory / name
        _export_package(folder, archive)
        entries.append({"id": row["id"], "name": folder.name, "title": row["title"], "description": description,
                        "version": version, "maturity": row["maturity"], "dependencies": row["dependencies"],
                        "platforms": HOSTS, "archive": name, "sha256": sha256(archive.read_bytes()).hexdigest()})
    catalog.write_text(json.dumps({"schema_version": "1.0.0", "skills": entries}, indent=2, ensure_ascii=False) + "\n")
    return verify(directory, catalog)


def verify(directory, catalog):
    entries = json.loads(catalog.read_text())["skills"]
    by_slug = {folder.name: folder for folder in packages()}
    if {row["name"] for row in entries} != by_slug.keys() or len(entries) != len(by_slug):
        raise ValueError("catalog does not match the canonical packages")
    for row in entries:
        name = row["archive"]
        if name != f'{row["name"]}-{row["version"]}.zip':
            raise ValueError("invalid archive reference")
        path = directory / name
        if sha256(path.read_bytes()).hexdigest() != row["sha256"]:
            raise ValueError("wrong individual archive fingerprint")
        folder = by_slug[row["name"]]
        with ZipFile(path) as archive:
            if archive.testzip() or str(folder.name + "/SKILL.md") not in archive.namelist():
                raise ValueError("invalid individual package")
            for item in archive.namelist():
                parts = item.split("/")
                if parts[0] != folder.name or any(part in {"", ".", ".."} for part in parts):
                    raise ValueError("invalid individual package member")
                file = folder.joinpath(*parts[1:])
                if archive.read(item) != file.read_bytes():
                    raise ValueError("archive diverges from canonical content")
    return len(entries)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("build", "verify"))
    parser.add_argument("directory", type=Path)
    parser.add_argument("--catalog", type=Path, default=ROOT / "catalog/distribution.json")
    args = parser.parse_args()
    try:
        run = build if args.operation == "build" else verify
        print(f"{run(args.directory, args.catalog)} individual archives verified")
    except (ValueError, OSError) as error:
        parser.exit(2, f"{error}\n")
