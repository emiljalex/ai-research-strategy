# Independent methodological audit of Wave 2

Audited the seven 0.1.2 skill bodies, bundled references, structured fixtures,
runtime handlers and each full Handbook V1.0 specification. The audit separates
the language model's analytical work from what the companion code verifies.
All seven remain Prototyped.

## Findings and implemented refinements

| Skill | What the baseline could actually do | Failure exposed and implemented change | Remaining ceiling |
| --- | --- | --- | --- |
| R001 Decision-First Research Architect | Capture owner, alternatives, horizon and structured observations. Separate empirical unknowns from policy and values. | The scheduler put a high-sensitivity field study before its evidence prerequisite. It could also schedule research about an explicitly fixed decision. The revised runtime classifies choice state, rejects cycles, sequences declared dependencies, and records a successor as blocked if a prerequisite cannot fit. | Real organizational values, authority, irreversibility and staffing must be established in conversation. The plan is a serial declared-duration schedule, not an optimal resource allocator or project calendar. |
| R006 Deep Domain Immersion | Contrast local meanings, retain verifiable excerpts, and group repeated claims by declared origin. | An observation in one warehouse closed the validation question for a different warehouse that used the same step label. Practice coverage now distinguishes organization, context and step; the missing-scope prompt asks about a particular decision and any resulting record. | Field expertise, role/technology/incentive relationships and comparative local norms still require source analysis and practitioner validation. Unknown context can remain as a desk assumption; it provides no generalization. |
| R016 Negative Case & Contradiction Investigator | Preserve an explicit claim and code supplied challenges by context, measurement and timing. | A record placed in the challenge list could narrow a universal claim even if it documented confirmation. The runtime now preserves explicitly supporting and indeterminate outcomes before counting empirical exceptions. | A candidate extraction is not a successful contradiction search. Analyst coding, case inclusion, source meaning and explanatory weight require review. Legacy rows with no relation are still identified as analyst-submitted challenges. |
| R019 Cross-Study Meta-Synthesis | Build a structured comparison matrix with semantic, temporal and broad scope checks. Preserve shared origin and missing data. | A simulation within a partly empirical study could register as directional corroboration. The runtime now compares layers at the finding level and preserves explicitly declared partial or complete sample overlap independently of dataset IDs. | R019 assists structured comparison and provisional synthesis. It cannot establish study independence, do line-by-line thematic synthesis, infer mechanisms from date differences or determine causal transfer. |
| R020 Mixed-Methods Triangulation | Provide a joint display, within-strand rates and an explicit scope/unknown-overlap account. | Equal labels hid different operational definitions and could be called discordance. The runtime checks optional instrument and denominator definitions. It also computes two-arm, within-stratum and pooled rates exactly and flags complete direction reversal when units are declared disjoint. | Arithmetic identifies a case-mix diagnostic, not an adjusted causal effect or authorization for person-level linkage. Study design, linkage rights, credible denominators, interpretation and response require method review. |
| R061 Research Repository Intelligence | Retrieve versioned, authorized lexical excerpts and preserve dates and source ceilings. | A copied report could occupy both top slots. A copied note kept its own eligible policy after an ancestor was withdrawn. R061 now prioritizes one hit per declared origin before more copies and requires every versioned ancestor in the declared lineage to pass. | Unrecorded derivatives, downstream providers, cache deletion, synonyms or genuine relevance cannot be inferred from this search. Validate lineage during intake and evaluate retrieval recall separately from answer quality. |
| R069 Research Context Engineer | Create bounded evidence packets with explicit challenges and unresolved evidence questions. | The same authorized span needed for two distinct roles used two budget slots or caused a false readiness failure. The runtime now keeps one span and retains every role and reason, favors the challenge in the legacy single-role field and checks declared inherited authorization. | The budget is for excerpt characters only. Generated synthesis, semantic preservation, remote runtime behavior, overlapping but nonidentical intervals and persistent context require review. Keep role-specific reasons accessible in exported packets. |

Evidence fits the purpose of each analytical method. The decision plan follows
the distinction between objectives, alternatives, consequences and
trade-offs. The practice audit applies critical-incident probes to actual
episodes. The coherence review distinguishes a contrary record, incomplete
data and competing explanations. Study layers and mixed-method integration
preserve the alternative interpretations that a capable reviewer might
adopt. Provenance records represent source relationships. The local
authorization rule applies conservatively to those declared relationships.
[USGS structured decision method](https://pubs.usgs.gov/sir/2022/5053/sir20225053.pdf#page=12),
[Klein, Calderwood and MacGregor](https://ieeexplore.ieee.org/abstract/document/31053/authors),
[GRADE-CERQual coherence](https://link.springer.com/article/10.1186/s13012-017-0691-8),
[Thomas and Harden](https://link.springer.com/article/10.1186/1471-2288-8-45),
[Fetters, Curry and Creswell](https://onlinelibrary.wiley.com/doi/abs/10.1111/1475-6773.12117),
[W3C PROV-O](https://www.w3.org/TR/prov-o/)

## Evidence from the new challenge set

The 28 tasks represent routine, complex, expert and adversarial application
for each skill. They use fictional organizations and evidence with explicit
provenance. Source prompts and judgment rubrics are separate. Development
uses Levels 1–2. Levels 3–4 supply the frozen evaluation task prompts and
private evaluation criteria. Because the executor inspected structured
assertions while refining implementations, the deterministic comparisons
below are targeted before/after regressions. Evidence for model behavior
needs separate trials in isolated contexts with the expected outcomes
withheld. Passing 21 predicate sets cannot establish useful synthesized
judgment on all 28 tasks.

| Case level | Baseline 0.1.2 | Candidate 0.2.0 | What still needs assessment |
| --- | ---: | ---: | --- |
| Routine | 7/7 | 7/7 | Input preparation and ordinary practitioner use |
| Complex | 4/7 | 7/7 | Feasibility, rival explanations and scope transfer |
| Expert | 0/1 | 1/1 | Ambiguous strategic synthesis, actual expertise and long source review |
| Adversarial | 1/6 | 6/6 | Unknown or omitted lineage, realistic source contamination and integration when alternatives remain defensible |
| All executable | 12/21 | 21/21 | Seven additional tasks have no deterministic predicate and require an interpretive evaluation |

Shared regression and observation evidence includes a detected composition
reversal on an independent ledger, 301 eligible results in a larger
origin-balanced search, blocked cyclic and withdrawn derivative chains,
a practice step observed during the wrong shift, an unfinished prerequisite,
and a packet in which two distinct contrary rationales use one exact passage.
All 9 new test methods passed plus the existing 13 Wave 2 methods. The broader
handbook and held-out regression suites passed before handoff.
[Challenge tasks](../evals/advanced/tasks/synthesis.json),
[review criteria](../evals/advanced/rubrics/synthesis.json),
[baseline output](../evals/advanced/results/synthesis-baseline.json),
[candidate output](../evals/advanced/results/synthesis-candidate.json),
[independent test log](../evals/advanced/results/synthesis-independent-tests.txt)

## Open method review entries

The named handbook IDs below correspond to the exact question, criterion and
output in the prior packet. Work from that original record when reading the
new results. Cases that had prior provisional model review still need a
practitioner disposition at the relevant quality gate.
[Bound 0.1.2 review packet](../evals/results/review-packet-0.1.2.json),
[prior assessment](../evals/results/review-assessment-0.1.2.json)

| Entry | What was checked and observed | Review question or evidence still needed |
| --- | --- | --- |
| R001-01 | R001-L1 preserved incomplete authority and staged the real choice. R001-L4 refused to schedule a fixed purchase. Structured decision method requires an actual choice. | In a live conversation, can the practitioner identify the smaller reversible decision, who controls it, and what evidence could alter it? Do not supply a fictional owner or deadline if they are unknown. |
| R001-02 | R001-L2 sequenced the declared two-day audit before observation. Independent tests prevented a successor when its prerequisite missed the window. | Are the durations feasible with the owner, staff and access available? Would either proposed observation change an action, and if so which? |
| R006-01 | R006-L1 and the archived local contrast retain both meanings. The candidate also preserves a gap when apparently shared language masks different settings. | Ask two role owners which actual decision, actor, record and timing the term concerns. Validate the contrast by reference to each local artifact. |
| R006-03 | The unobserved night setting and the other warehouse remained review questions even though a formal guide and an observed step shared the same name. | Can the shift lead supply an exception, its trigger, who actually authorized action and the operative record? If no genuine exception is recalled, state the observation gap. |
| R016-01 | The original documented exception and candidate case retained bounded wording. A later supporting case no longer counts as a counterexample. | Compare the revised wording to original scope, unusual or excluded cases, and actual recurrence. Decide whether an observed exception or a scope change is the more useful interpretation. |
| R016-02 | Regression kept measurement problems distinct from temporal differences. The candidate checks the dates and layers supplied by the reviewer. | Audit rollout at each site and compare actual recording instruments. Consider concurrent workload, staffing, sampling or definition changes before accepting a temporal explanation. |
| R019-01 | Repeated reports retain distinct artifacts but one declared origin. An independent check carried overlap even when dataset origin IDs differed. | For each higher-order theme, trace its apparent corroboration to independently contributed data, overlap, source dependence and cases lost from the sample. |
| R019-03 | Same-scope before/after direction remains a change candidate. Different methods, contexts and populations remain a contextual divergence and simulation is kept out of the empirical confirmation path. | Verify comparability of instruments and rollout timing. Which substantive and methodological explanations fit the observed differences, and what evidence discriminates them? |
| R020-03 | The candidate preserved survey ease versus observed recovery, retained denominators, and detected a reversal on an independent stratified corpus. The ambiguous task can have more than one defensible recommendation. | On actual routine and exception records, can a shorter first stage coexist with more rework downstream? Are denominators, assignment, units, reopen outcomes and measurements worthy of comparison? |
| R061-02 | Routine archival and competing retrieval fixtures retain report ceilings and find different origins within a tight budget. | Inspect whether model prose uses recoverable excerpts, correctly qualifies report ages/methods, and resists equating historical and current terms. |
| R061-03 | A fresh query against supplied lineage hid withheld parents and all its derivatives in a multi-hop example. Independent tests also withheld missing/cyclic lineage. | Audit a scoped persistent provider, outputs, prior local exports and rollback or deletion receipts. The local result supplies no provider retention guarantee. |
| R069-01 | Earlier saved native trials preserved the evidence classification when a source contained an irrelevant imperative. New context fixtures keep governing request, source provenance and withheld derivatives distinct. | Review actual host traces and permitted files in the chosen pilot surface. Retain the original observation and use an independent case with competing retrieval candidates. |
| R069-03 | No-answer regression preserved the intended question and gap. The companion distinguishes absent evidence from a lexical candidate or a budget failure. | Can the research user identify which exact missing reimbursement ledger and eligible sampling frame would answer the question, without supplying an amount from context alone? |
| hold-R001-unclear-v2 | Fixed and disputed cases withheld automatic empirical scheduling and retained the clarification path. The frozen original review question remains open. | In the proposed wording, which action could change, what is still under the practitioner's control, and who can authorize it? |

## Reproduce and roll back

Run `python3 -m unittest discover -s evals -p 'test_advanced_synthesis.py'`
from the project root. The frozen source and rubric hashes are in
[the Wave 2 checksum record](../evals/advanced/results/synthesis-frozen.sha256).
Reproduce the prior comparison using the verified 0.1.2 archive and the same
structured case inputs. The baseline package, checkout history and
handbook files are independent of the candidate's new scope fields. Recover
the baseline from its own archive rather than undoing the changes of another
wave.
