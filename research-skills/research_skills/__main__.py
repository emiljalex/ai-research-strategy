"""Run the library against explicitly prepared local inputs."""

import argparse
import json
from pathlib import Path
import sys

from . import CONTRACT, VERSION
from .archive_pilot import run_archive_pilot
from .evidence import validate_bundle
from .grader_calibration import evaluate_grader_calibration
from .imports import import_manifest
from .media import inspect_media, inspect_screenshots
from .migration import migrate_evidence
from .operator_trials import evaluate_operator_trials
from .registry import read_json, route, skill
from .review_packets import assess_reviews, build_review_packet
from .withdrawal import verify_withdrawal


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=VERSION)
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run", help="run a skill's deterministic companion")
    run.add_argument("skill_id")
    run.add_argument("input")
    check = sub.add_parser("validate", help="validate versioned evidence and requested use")
    check.add_argument("input")
    check.add_argument("--purpose", required=True)
    check.add_argument("--principal", required=True)
    importer = sub.add_parser("import", help="extract text from authorized manifest entries")
    importer.add_argument("input")
    local_handlers = {
        "import": import_manifest, "inspect-media": inspect_media, "inspect-screenshots": inspect_screenshots,
        "verify-withdrawal": verify_withdrawal, "run-archive-pilot": run_archive_pilot,
    }
    pure_handlers = {"evaluate-operator-trials": evaluate_operator_trials,
                     "calibrate-grader": evaluate_grader_calibration}
    for operation, description in (
        ("inspect-media", "read paired authorization-scoped synchronization markers"),
        ("inspect-screenshots", "extract text candidates from authorized local screenshots on macOS"),
        ("verify-withdrawal", "inspect declared local withdrawal receipts"),
        ("run-archive-pilot", "prepare an authorization-scoped decision review packet"),
        ("evaluate-operator-trials", "compare observed matched operator trials"),
        ("calibrate-grader", "assess exact agreement against separately adjudicated cases"),
    ):
        sub.add_parser(operation, help=description).add_argument("input")
    packet = sub.add_parser("build-review-packet", help="bind review questions to saved candidate evidence")
    packet.add_argument("input", help="handbook acceptance report")
    packet.add_argument("held_out", help="held-out report for the same candidate")
    review = sub.add_parser("assess-reviews", help="read reviewer submissions against a bound packet")
    review.add_argument("input", help="trusted review packet")
    review.add_argument("submission")
    migration = sub.add_parser("migrate-evidence", help="validate a legacy findings handoff for the current consumer")
    migration.add_argument("input")
    migration.add_argument("--purpose", required=True)
    migration.add_argument("--principal", required=True)
    routing = sub.add_parser("route", help="identify a skill or ask for a bounded selection")
    routing.add_argument("request")
    args = parser.parse_args(argv)
    try:
        if args.command == "route":
            result = route(args.request)
        else:
            payload = read_json(args.input)
            if not isinstance(payload, dict):
                raise ValueError("input must be a JSON object")
            if args.command in local_handlers:
                result = local_handlers[args.command](payload, Path(args.input).resolve().parent)
            elif args.command in pure_handlers:
                result = pure_handlers[args.command](payload)
            elif args.command == "build-review-packet":
                result = build_review_packet([payload, read_json(args.held_out)])
            elif args.command == "assess-reviews":
                result = assess_reviews(payload, read_json(args.submission))
            elif args.command == "validate":
                result = validate_bundle(payload, args.purpose, args.principal)
            elif args.command == "migrate-evidence":
                result = migrate_evidence(payload, args.purpose, args.principal)
            else:
                skill_id = args.skill_id.upper()
                version = payload.get("contract_version", CONTRACT)
                if version != CONTRACT:
                    raise ValueError(f"unsupported contract_version {version!r}; expected {CONTRACT}")
                result = {"skill_id": skill_id, "implementation_version": VERSION,
                          "contract_version": CONTRACT, "result": skill(skill_id)(payload)}
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    except (OSError, ValueError, KeyError, TypeError, ImportError) as error:
        print(f"research-skills: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
