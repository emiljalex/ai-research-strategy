# Process Provenance Architect methods

Each `entities` record has an `id` and `version`. Assign a distinct ID to each version, such as `codebook-2`. For each activity supply `id`, `actor`, `operation`, ordered `inputs` and `outputs` lists of entity IDs, `status` (succeeded, failed, manual_override, unknown), and `basis` (observed, reconstructed). Add `tool_version`, `model`, `timestamp`, `review_status`, `failure_code`, `declared_rationale_ref`, and `access_scope` when known. Set `requires_model` or `requires_tool_version` whenever the omitted setting affects reconstruction. A failed or unknown event retains the attempted operation. Use a versioned attempt record as input to any later review.

In a worked example, codebook v1 feeds coded segment A, v2 feeds segment B, and both segments feed a finding. Querying v1 identifies A and the finding, while B retains its v2 lineage. A failed agent write and a researcher’s manual correction both stay in chronological view.

A consistent activity graph supports reviewing how work was performed.
For observed activities, `inputs_used_at` and `outputs_available_at` record
actual entity use and availability with comparable, timezone-qualified
clocks. Use these fields only when the same time applies to all listed
inputs or outputs for that activity. Contradictory times remain a trace gap
and limit repeatability. Job start, job end, and log time alone are inadequate
to establish entity use or generation. Byte-for-byte reproduction requires
a separate rerun with the artifacts, tool versions, parameters and state.
[W3C PROV Constraints, generation precedes usage](https://www.w3.org/TR/prov-constraints/#generation-precedes-usage)

Method source: W3C distinguishes an entity, the activity that used or generated it, and the accountable agent. The ordered JSON trace uses these concepts and the package’s local contract. [PROV-DM](https://www.w3.org/TR/prov-dm/)
