---
name: rs-072-research-data-pipeline-engineer
description: Normalize authorized legacy research or new study artifacts into a versioned source manifest, preserve missing metadata, detect duplicates, and trace change impact. Use for repeatable ingestion or source correction before downstream research analysis.
metadata:
  skill-id: R072
  version: "0.2.0"
---

# Research Data Pipeline Engineer

Use for source intake and version checks. Use R062 for unsettled reuse authority and R010 for segment and quote preparation.

1. Assign stable IDs and pin historical source versions. Capture format, study, permissions, source-of-record locators, known collection limitations, and extraction method. Record inaccessible or unsupported inputs without equating a historical summary to participant material.
2. Supply `sources` with authorized extracted text, `purpose`, and `principal`. Preserve original text and offsets. See [input and change control](references/method.md) for structured text and corrections.
3. Run `python3 -m research_skills run R072 input.json`. Compare the manifest to the prior authorized manifest, check duplicates and excluded IDs, and retain the original media outside this derived output.
4. Investigate exact text matches and declared common origins separately. Preserve both custody identities when several reports contain the same evidence. Keep ambiguous structured files out of the normalized layer until the owner resolves them.
5. On correction or removal, traverse downstream dependencies and verify each required action. Forward authorized `sources` to R010, R061, or R058.

Run the local companion with this [synthetic input](assets/example.json) to see the returned artifact.

Use [local withdrawal verification](../../docs/local-withdrawal.md) to check declared derivatives against their existing dispositions. Semantic replacement quality and coverage outside the declared inventory remain owner decisions.

Use [archive-to-decision pilot intake](../../docs/archive-pilot.md) to check versioned source fixity and permissions before preparing a reviewer packet. The runner uses only sources declared in its input manifest.
