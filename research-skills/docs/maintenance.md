# Maintenance

Use [R076](../catalog/skill-index.md#skill-index) to maintain the library.
Select the proposed change and artifact owner. State which user task should
improve and which method claims still need review. Establish acceptance and
failure criteria before comparing candidates. Use stable skill IDs and preserve
the handbook plus prior observed evaluation results.

## Change a skill

1. Update the canonical `SKILL.md`, method reference, and only the companion
   logic that needs changing. Keep the discovery description specific enough
   to distinguish adjacent skills.
2. Keep the same ID and slug for compatible changes. Version incompatible
   wire changes. Write down which required fields, values or behaviors change.
3. Add or update development fixtures. Keep a genuine regression for a
   discovered flaw. Retain held-out inputs and prior results when a case itself
   needs correction. Generate the registry with `python3 tools/build_catalog.py`.
4. Run the package examples, the test suite, the acceptance matrix, held-out
   gates and relevant demos. Ask a researcher to grade the marked rubric
   checkpoints. Repeat comparable model trials for high-variance tasks.
5. Update the project checkpoint and changelog. For a reviewed release,
   create a fresh portable export and verify readback in a clean extraction.

```sh
python3 -m unittest discover -s evals -v
python3 tools/evaluate.py acceptance --output evals/results/acceptance-candidate.json
python3 tools/evaluate.py held-out --output evals/results/held-out-candidate.json
python3 tools/build_catalog.py
```

## Continue and recover

For a new skill, start with its three cataloged handbook tests, decide whether
deterministic software is warranted, and add a narrow negative activation case.
Use the [roadmap](../catalog/development-backlog.md) for related prerequisites.
The public source catalog is maintained from the 76 text specifications and the identifier map in `catalog/specifications.json`.

For the documented legacy findings collection, use `migrate-evidence` to
validate the candidate JSON against the current consumer. For a migration,
preserve the original artifact and hash, make a versioned
copy, validate required values and references, and run actual consumer tests
on both old and new records. If interpretation or a downstream action changes,
get named owner review. For rollback, stop processing, restore the previously
verified bundle to a separate directory and reopen Codex there. Process pending
work from authorized sources according to the older contract. Local checkout
state can be reviewed with Git before creating an authorized commit or tag.

When a run fails, retain the observed error, input version, operation and any
written artifacts. Recheck the exact boundary in an isolated directory. Reuse
the input unchanged for a bounded retry. Record old and new evidence with the
next checkpoint. Do not use an incomplete result as evidence for a decision.


## Verify an expansion candidate

Use distinct output paths during development. Verify the frozen fixtures with
`shasum -a 256 -c evals/expansion/frozen.sha256`. Run `python3 tools/advanced_eval.py --suite expansion runtime --output PATH` and `python3 tools/run_expansion_demos.py --verify`. The original `advanced` suite remains a separate regression over Waves 1–4.

Use `python3 tools/verify_expansion_release.py PACKAGE.zip --distribution DIRECTORY --output RECEIPT.json` to test the full ZIP, extract fresh, run checks, rebuild the same ZIP and verify all individual archives. Authoring requires the exact source text, an independent case, preserved failed evidence, and review of conceptual distinctions. Begin the next 40 skills from the [roadmap](../catalog/development-backlog.md).
