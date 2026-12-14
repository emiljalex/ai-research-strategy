# Method review packets

Generate a packet from the saved handbook acceptance and held-out run reports
for the same candidate. The packet includes the rubric question and actual
observation for each requested review, plus any deterministic failure in
either suite. The packet excludes elapsed runtime from its content hash so a
repeat with equivalent evidence on the same host and model produces the same
review identifiers.

`build_review_packet([acceptance_report, held_out_report])` returns a local
packet. Supply it to `assess_reviews(packet, submission)` with the candidate
version, the packet's SHA-256, and an array of case adjudications. An empty
array reports all requested cases as unscored. Each adjudication needs the
case's `suite`, `id`, and `case_sha256`; the reviewer's `id`, `kind` and
`expertise`; a 0, 1 or 2 `score`; a `rationale`; one or more
`evidence_refs`; and a boolean `critical_failure` flag. Use the case ID to find the original stimulus in the acceptance or held-out
fixtures. The packet binds the saved observation and review question. Keep the
source fixture and any approved materials the reviewer checked with the
review record so someone can reproduce the judgment.

From the project root, generate the bound packet and validate a saved submission.

```sh
python3 -m research_skills build-review-packet evals/results/acceptance-0.2.0.json evals/results/held-out-0.2.0.json
python3 -m research_skills assess-reviews packet.json submission.json
```

Save the packet and submission only where their evidence is authorized.

A stated human score of 2 counts as satisfactory for that case. A score of
0 or 1 calls for correction. Model reviews remain provisional. Any critical
flag or saved deterministic failure blocks this method review gate. A fresh
run changing the observation, rubric question, host context or candidate
requires re-binding the adjudication. A change limited to elapsed timing or
record order preserves the binding. The submitted packet and the underlying
reports stay unchanged.

Generate the packet from trusted local reports for the intended candidate.
The content hashes identify evidence and versions, and the reviewer fields
are claims from the submitted record. The project owner verifies the identity,
expertise, authority, and independence of the reviewers. Check the approved
dataset and indicated deployment conditions separately. For review outcomes,
record the case, exact evidence, rationale and remaining limits before making
a release decision. [Release gates](../evals/rubrics/release-gates.md)
