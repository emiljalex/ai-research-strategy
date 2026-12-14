"""Read-only verification of withdrawal receipts against a declared local inventory."""

from contextlib import contextmanager
from graphlib import CycleError, TopologicalSorter
from hashlib import sha256
import os
import re
import stat

from .evidence import can_use
from .foundation import _actions, _ids, _impacts, _index, _rows, _text


MAX_SCOPE_ENTRIES = 10_000
MAX_PATH_DEPTH = 32
MAX_DIGEST_BYTES = 64 * 1024 * 1024


def _parts(locator):
    parts = locator.split("/")
    if len(parts) > MAX_PATH_DEPTH or any(
        part in {"", ".", ".."} or re.search(r"[\\:\x00-\x1f\x7f]", part)
        for part in parts
    ):
        raise ValueError("withdrawal locators must be bounded relative paths")
    return tuple(parts)


def _required_ids(record, field):
    identifiers = _ids(record, field)
    if not identifiers or len(set(identifiers)) != len(identifiers):
        raise ValueError(f"{field} must contain at least one distinct identifier")
    return identifiers


def _manifest(data):
    _text(data, "purpose")
    _text(data, "principal")
    sources = set(_required_ids(data, "source_ids"))
    withdrawn = _required_ids(data, "withdrawn_ids")
    if not set(withdrawn) <= sources:
        raise ValueError("withdrawn_ids must identify declared sources")

    scopes = _index(_rows(data, "scopes"))
    derivatives = _index(_rows(data, "tracked_derivatives"))
    if sources & derivatives.keys():
        raise ValueError("source and derivative IDs must be disjoint")
    scope_paths = {
        identifier: _parts(_text(scope, "directory")) for identifier, scope in scopes.items()
    }
    folded = [tuple(part.casefold() for part in path) for path in scope_paths.values()]
    for i, scope_path in enumerate(folded):
        if any(scope_path[:len(other)] == other for j, other in enumerate(folded) if i != j):
            raise ValueError("withdrawal inventory scopes must be distinct and nonoverlapping")

    locations, dependencies = {}, {}
    for identifier, derivative in derivatives.items():
        dependencies[identifier] = _required_ids(derivative, "inputs")
        if not set(dependencies[identifier]) <= sources | derivatives.keys():
            raise ValueError("withdrawal lineage has an undeclared dependency")
        scope_id, filename = derivative.get("scope_id"), derivative.get("file")
        if scope_id is None and filename is None:
            continue
        if not isinstance(scope_id, str) or scope_id not in scopes:
            raise ValueError("derivative requires a declared scope_id")
        locations[identifier] = (scope_id, _parts(_text(derivative, "file")))
    folded_locations = {
        (scope_id, tuple(part.casefold() for part in path))
        for scope_id, path in locations.values()
    }
    if len(folded_locations) != len(locations):
        raise ValueError("withdrawal derivative locators must be distinct")

    try:
        TopologicalSorter(dependencies).prepare()
    except CycleError as error:
        raise ValueError("withdrawal lineage contains a dependency cycle") from error

    actions = _rows(data, "dispositions")
    if not _index(actions).keys() <= derivatives.keys():
        raise ValueError("dispositions must identify declared derivatives")
    normalized = _actions(sorted(derivatives), actions)
    digests = {record["id"]: record.get("sha256") for record in actions}
    for action in normalized:
        digest = digests.get(action["id"])
        if action["status"] == "rederived" and (
            not isinstance(digest, str) or not re.fullmatch(r"[a-f0-9]{64}", digest)
        ):
            raise ValueError("a rederived disposition requires a lowercase SHA-256 digest")
        action["sha256"] = digest
    affected = _impacts(derivatives.values(), withdrawn)
    return scopes, scope_paths, derivatives, locations, {
        action["id"]: action for action in normalized if action["id"] in affected
    }


@contextmanager
def _directory(path, parent=None):
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_DIRECTORY, dir_fd=parent)
    try:
        yield descriptor
    finally:
        os.close(descriptor)


@contextmanager
def _descend(root, parts):
    if not parts:
        yield root
        return
    with _directory(parts[0], root) as directory, _descend(directory, parts[1:]) as leaf:
        yield leaf


def _inventory(root, known):
    """Count unnamed gaps without opening files or copying their names into output."""
    counts = {"unlisted_files": 0, "uninspected_entries": 0, "entries_examined": 0}

    def scan(directory, prefix=()):
        if len(prefix) >= MAX_PATH_DEPTH:
            counts["uninspected_entries"] += 1
            return
        try:
            with os.scandir(directory) as entries:
                for entry in entries:
                    if counts["entries_examined"] >= MAX_SCOPE_ENTRIES:
                        counts["uninspected_entries"] += 1
                        return
                    counts["entries_examined"] += 1
                    relative = (*prefix, entry.name)
                    mode = entry.stat(follow_symlinks=False).st_mode
                    if stat.S_ISDIR(mode):
                        with _directory(entry.name, directory) as child:
                            scan(child, relative)
                    elif stat.S_ISREG(mode):
                        counts["unlisted_files"] += relative not in known
                    else:
                        counts["uninspected_entries"] += 1
        except OSError:
            counts["uninspected_entries"] += 1

    scan(root)
    return counts


def _file_signature(item):
    return (item.st_dev, item.st_ino, item.st_mode, item.st_size, item.st_mtime_ns, item.st_ctime_ns)


def _file_state(directory, path, expected=None):
    """Check pathname state and optionally the receipt's expected replacement digest."""
    try:
        with _descend(directory, path[:-1]) as parent:
            mode = os.stat(path[-1], dir_fd=parent, follow_symlinks=False).st_mode
            if not stat.S_ISREG(mode):
                return "uninspectable"
            if expected is None:
                return "present"
            descriptor = os.open(path[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
            with os.fdopen(descriptor, "rb") as handle:
                before = os.fstat(descriptor)
                if not stat.S_ISREG(before.st_mode) or before.st_size > MAX_DIGEST_BYTES:
                    return "uninspectable"
                digest = sha256()
                size = 0
                while chunk := handle.read(1024 * 1024):
                    size += len(chunk)
                    if size > MAX_DIGEST_BYTES:
                        return "uninspectable"
                    digest.update(chunk)
                after = os.fstat(descriptor)
                name = os.stat(path[-1], dir_fd=parent, follow_symlinks=False)
                if not _file_signature(before) == _file_signature(after) == _file_signature(name):
                    return "uninspectable"
                return "digest_matches" if digest.hexdigest() == expected else "digest_mismatch"
    except FileNotFoundError:
        return "absent"
    except OSError:
        return "uninspectable"


def _scope_results(directory, scope_id, derivatives, locations, actions, purpose, principal):
    paths = {identifier: path for identifier, (owner, path) in locations.items() if owner == scope_id}
    counts = _inventory(directory, set(paths.values()))
    observations = {}
    for identifier in paths.keys() & actions.keys():
        if not can_use(derivatives[identifier], purpose, principal):
            observations[identifier] = "authorization_missing"
            continue
        action = actions[identifier]
        if action["status"] in {"removed", "rederived"}:
            digest = action["sha256"] if action["status"] == "rederived" else None
            observations[identifier] = _file_state(directory, paths[identifier], digest)
    return {"id": scope_id, "state": "inventoried", **counts}, observations


def verify_withdrawal(data, base):
    """Verify local observations for declared dependencies using a trusted manifest directory."""
    scopes, scope_paths, derivatives, locations, actions = _manifest(data)
    purpose, principal = data["purpose"], data["principal"]
    authorized = {identifier for identifier, scope in scopes.items() if can_use(scope, purpose, principal)}
    inventory = [
        {"id": identifier, "state": "authorization_missing"}
        for identifier in scopes if identifier not in authorized
    ]
    observed = {}
    if authorized:
        if os.open not in os.supports_dir_fd or os.stat not in os.supports_dir_fd or os.scandir not in os.supports_fd:
            raise ValueError("withdrawal verification requires descriptor-relative POSIX file access")
        with _directory(base) as root:
            for scope_id in sorted(authorized):
                try:
                    with _descend(root, scope_paths[scope_id]) as directory:
                        scope_inventory, observations = _scope_results(
                            directory, scope_id, derivatives, locations, actions, purpose, principal
                        )
                    inventory.append(scope_inventory)
                    observed.update(observations)
                except OSError:
                    inventory.append({"id": scope_id, "state": "uninspectable"})

    affected = []
    for identifier, action in actions.items():
        scope_id = locations.get(identifier, (None,))[0]
        claimed = action["status"]
        local_state = observed.get(identifier, "uninspected")
        agrees = (claimed, local_state) in {("removed", "absent"), ("rederived", "digest_matches")}
        contradicts = (claimed, local_state) in {
            ("removed", "present"), ("rederived", "absent"), ("rederived", "digest_mismatch"),
        }
        assessment = "local_observation_agrees" if agrees else "receipt_contradicted" if contradicts else "unresolved"
        affected.append({
            "id": identifier, "scope_id": scope_id, "claimed_disposition": claimed,
            "receipt_recorded": bool(action["receipt"]), "local_observation": local_state,
            "assessment": assessment,
        })
    has_gaps = any(scope["state"] != "inventoried" or scope["unlisted_files"] or scope["uninspected_entries"]
                   for scope in inventory)
    local_checks_pass = bool(affected) and not has_gaps and all(
        item["assessment"] == "local_observation_agrees" for item in affected
    )
    return {
        "affected": affected, "inventory": sorted(inventory, key=lambda scope: scope["id"]),
        "status": "local_checks_pass" if local_checks_pass else "review_required",
        "closure": "owner_review_required",
    }
