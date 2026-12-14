# Archive-to-decision pilot

The runner prepares a review packet from an explicitly scoped archive. It
frames the choice, checks authorization, imports versioned sources, retrieves
candidate evidence, preserves specified counterevidence and validates
researcher-supplied claims and locators. Nothing in the output approves a
decision or qualifies the library.

## Local Intake

Em’s Office owners can place approved source copies in
`an approved local research folder`. Keep the actual archive,
manifest and outputs in their authorized local directories. The versioned
library bundle contains synthetic fixtures only. Placing a file in the
folder does not start an assessment or confer rights for a different purpose.

Use the [synthetic pilot manifest](../demonstrations/historical-archive/inputs/pilot-manifest.json)
as a template. Put the real manifest at the root of the approved source
files and set `dataset_class` to `approved_archive`. Record `authorization_ref`,
the approved purpose, principal, and a named reviewer with
`reviewer_kind` of `human` or `model`. Model review is provisional. Pin each
permitted original to its SHA-256 in `expected_original_sha256`. The manifest
must carry per-source access policies and versioned source and study IDs.
The authorizing owner verifies scope, identity and retention. The runner
checks the supplied policies and file bytes.

Run from the library root.

```sh
python3 -m research_skills run-archive-pilot /path/to/approved/archive/manifest.json
```

By default the tool writes JSON to stdout. Redirect it only to a location
authorized for the same evidence. A request can omit curated excerpts and
claims for an initial retrieval pass. It then produces a scoped evidence gap
or lexical candidates for inspection. Supply exact versioned locators for
required supporting and challenging excerpts. Add claims with named evidence
links after the researcher reads the passages. Original page, cell, slide
or decoded-text locator annotations appear alongside extracted-text offsets.
A failing exact quote, stale required source, invalid relationship or other
evidence-integrity issue remains visible.

## Replay the synthetic exercise

```sh
python3 -m research_skills run-archive-pilot demonstrations/historical-archive/inputs/pilot-manifest.json
```

The exercise authorizes four files and withholds one. It preserves an older
report's limited context and a newer queue entry as contrary evidence to an
overbroad statement about supervisor review. The report and its copy represent
the same research origin. Claim auditing checks the locators. A reviewer
decides whether the older and newer settings are comparable. The test inputs
exercise the implementation with fictional records. [Observed local run](../evals/results/archive-pilot-0.1.2.json)
