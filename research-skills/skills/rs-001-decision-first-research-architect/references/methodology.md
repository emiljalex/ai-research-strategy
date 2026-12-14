# Decision-First Research Architect methods

Use the problem, objectives, alternatives, consequences, and trade-offs sequence as scaffolding. Start by asking what action could change and when the owner will decide. Then ask for the smallest observation that could make each proposed alternative unworkable. Link proposed research to uncertainty IDs and mark supplied estimates separate from assumptions. Use evidence already available before fieldwork when it can answer the same question.

**Feasibility.** The sequence uses calendar-day, serial, caller-supplied durations, sorted by declared decision sensitivity and then shorter duration. It is a feasibility sketch. Account for access delays, recruitment, business holidays, review, and dependencies before accepting it. If no method fits, narrow the question, surface the cost of delay, or seek a new decision checkpoint from the owner. A high-risk irreversible option may require legal or operational review irrespective of research confidence.

**Outputs.** The tool returns `decision_contract`, `evidence_matrix`, `research_sequence`, and nonresearch referrals. Use these as source data for a decision memo and CSV. Add success criteria and affected-population details only when sourced or clearly proposed. The researcher reviews whether observations genuinely distinguish options.

**Source.** USGS, *A Structured Decision-Making Framework for Managing Cyanobacterial Harmful Algal Blooms in New York State Parks* (2022), section 2 and appendix 1. It supplies a concrete PrOACT elicitation workflow. Its environmental case and thresholds apply to that setting. [USGS report](https://pubs.usgs.gov/sir/2022/5053/sir20225053.pdf)

## Advanced cases

In a structured input, `decision.state` accepts `open`, `fixed`, or `authority_disputed`. The companion does not schedule evidence gathering for the latter two states. `uncertainties[].depends_on` lists IDs from the same decision. Resolved prerequisites and earlier feasible research can unblock a successor within the supplied day horizon. Treat the result as a serial plan based on declared durations; confirm the working-day calendar and staffing with the owner.
