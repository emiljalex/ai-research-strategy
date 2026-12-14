# Maintenance and contributions

Use the stable R-number for proposed changes. Link the relevant handbook requirement, state what operation changes, and describe the evidence or failure the change addresses. Use synthetic or otherwise authorized inputs in a public issue, example or test. Review the methodological distinction and any compatibility impact in addition to output structure.

Reproduce an issue from a clean checkout inside this directory. Run `python3 -m unittest discover -s evals`, `python3 tools/evaluate.py acceptance`, `python3 tools/evaluate.py held-out`, and `python3 tools/run_expansion_demos.py --verify`. See the [maintenance guide](docs/maintenance.md) for held-out boundaries, packaging and registry generation.

The project has no selected public reuse license. Seek clarification through the existing repository for licensing questions before relying on broader redistribution or reuse rights. Third-party sources retain their own terms. [Publication scope](docs/publication.md)
