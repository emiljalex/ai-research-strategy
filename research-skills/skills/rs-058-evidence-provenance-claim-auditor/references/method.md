# Evidence Provenance & Claim Auditor methods

See the shared evidence contracts for locators. Add `origin_id` to a source only when lineage is established. Count independent participants only after establishing where the observation originated and who contributed it. A historical report provides report-level evidence even when its own wording can be matched exactly. An inaccessible transcript remains unverified. Mark a quote from a report as a quotation of that report rather than attributed interview speech.

A claim may include `calculation: {"count": 4, "total": 10, "stated_percent": 40, "tolerance_pp": 0.1}` when the draft includes a count-based percentage. The arithmetic check reconciles those supplied values. Validate the units, denominator inclusion rule, and linkage to authorized evidence independently. Optional `downstream_artifacts` identifies affected materials for recheck.

When a denominator has an accessible source record, set
`calculation.denominator_evidence_id` and include that evidence in support.
Place `scope.population` and `scope.unit` on both the claim and that
evidence. Include `period` and `construct` if either is material. Mismatched
or unresolved declared fields stop the audit of that quantitative claim.
Analysts still check that scope tags and counts describe real source data,
including eligibility, missing attempts, and denominator membership.

In a worked example, “Everyone found approvals easy” cites five summaries of one interview. Mark the summaries with the same origin ID. The ledger records one declared origin, null independent participant count, and a report ceiling. Reword only after checking what the summaries actually say and whether the original exists.

Method source: W3C’s provenance model distinguishes entities and derivations. It supports lineage representation. Inference, wording, and evidence strength remain explicit methodological reviews. [PROV-DM](https://www.w3.org/TR/prov-dm/)
