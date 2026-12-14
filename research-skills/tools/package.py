"""Install project-scoped skill links and export a private standalone archive."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
HOST_PATHS = {"codex": ".agents/skills", "claude-code": ".claude/skills"}
RELEASE_DIRECTORIES = ("catalog", "demonstrations", "docs", "evals", "pilot", "project-state",
                       "research_skills", "shared", "skills", "specifications", "tools")
RELEASE_NAMES = ("AGENTS.md", "CHANGELOG.md", "README.md", "CONTRIBUTING.md")


def packages(root=ROOT):
    plans = json.loads((root / "catalog/release-plan.json").read_text())
    expected = {int(code[1:]) for group in plans["waves"] for code in group}
    discovered = {}
    for manifest in sorted((root / "skills").glob("*/SKILL.md")):
        slug = manifest.parent.name
        match = re.fullmatch(r"rs-(\d{3})-[a-z0-9]+(?:-[a-z0-9]+)*", slug)
        if not match or len(slug) > 64:
            raise ValueError(f"invalid package directory {slug}")
        number = int(match[1])
        if number in discovered:
            raise ValueError(f"more than one package for R{number:03}")
        chunks = manifest.read_text().split("---\n", maxsplit=2)
        if len(chunks) != 3 or chunks[0] or not chunks[2].strip():
            raise ValueError(f"invalid skill body in {slug}")
        if f"name: {slug}" not in chunks[1].splitlines():
            raise ValueError(f"packaging manifest name disagrees with directory {slug}")
        description = re.search(r"^description: (.+)$", chunks[1], re.M)
        if not description or not 1 <= len(description[1].strip()) <= 1024:
            raise ValueError(f"missing or invalid discovery description in {slug}")
        discovered[number] = manifest.parent
    if set(discovered) != expected:
        raise ValueError(f"package set disagrees with release plan: {sorted(expected ^ set(discovered))}")
    return list(discovered.values())


def link(root, host, remove=False):
    source_set = packages(root)
    destination = root
    for part in HOST_PATHS[host].split("/"):
        destination = destination / part
        if destination.is_symlink() or (destination.exists() and not destination.is_dir()):
            raise ValueError(f"project skill destination must be a real directory: {destination}")
    managed = [destination / source.name for source in source_set]
    for target, source in zip(managed, source_set):
        if target.is_symlink() and target.resolve() == source.resolve():
            continue
        if target.exists() or target.is_symlink():
            raise ValueError(f"refusing to replace existing skill {target}")
    if remove:
        for target in managed:
            if target.is_symlink():
                target.unlink()
    else:
        destination.mkdir(parents=True, exist_ok=True)
        prefix = Path("../..")
        for target in managed:
            if not target.is_symlink():
                target.symlink_to(prefix / "skills" / target.name, target_is_directory=True)
    return len(managed)


def export(output, root=ROOT):
    packages(root)
    files = [root / name for name in RELEASE_NAMES]
    for name in RELEASE_DIRECTORIES:
        files.extend(p for p in (root / name).rglob("*") if p.is_file()
                     and "__pycache__" not in p.parts and not p.name.startswith("."))
    if any(p.is_symlink() for p in files):
        raise ValueError("canonical release files must be regular files")
    contents = {}
    for path in files:
        name = path.relative_to(root).as_posix()
        contents[name] = path.read_bytes()
    checksums = "".join(f"{sha256(value).hexdigest()}  {name}\n" for name, value in sorted(contents.items()))
    contents["MANIFEST.sha256"] = checksums.encode()
    with ZipFile(output, mode="x", compression=ZIP_DEFLATED) as archive:
        for name, value in sorted(contents.items()):
            info = ZipInfo(f"ai-research-skills/{name}", (2026, 12, 13, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            archive.writestr(info, value)
    return len(contents)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for command in ("install", "remove"):
        operation = sub.add_parser(command)
        operation.add_argument("--host", required=True, choices=HOST_PATHS)
    bundle = sub.add_parser("export")
    bundle.add_argument("file", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "export":
            print(f"Exported {export(args.file)} archive members to {args.file}")
        else:
            count = link(ROOT, args.host, remove=args.command == "remove")
            print(f"{args.command}: {count} project-scoped skill paths checked")
    except (OSError, ValueError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
