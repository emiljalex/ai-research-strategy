# Join evidence, premise and decision

Theory-of-change reasoning distinguishes intermediate steps, mechanisms and enabling conditions. Work backward from a decision and identify which propositions must hold for individual pathways. Check alternative paths as well as required links. Use cases where a value judgment changes the choice separately from cases where empirical evidence changes the choice.

For sensitivity, consider two plausible values or qualitative states for a disputed premise, hold other major conditions explicit, and walk their implications through reversible and irreversible alternatives. Record whether the decision changes and the smallest authorized check needed to discriminate. Avoid composite scores with invented probabilities or unreviewed trade-offs. Shared origin indicates dependence in the evidence and equivalence denotes the same proposition. Both require a researcher to verify the link.

Provide `decision` and `assumptions` containing `id`, `statement`, `source_id`, `locator`, `assertion` (direct or inferred), and `type`. Keep raw evidence access in the governed evidence workflow. Set `depends_on` to prerequisite IDs, `equivalent_to` for a verified shared proposition and `origin_id` for the underlying evidence. Include `evidence_status`, `evidence_ids`, `consequence`, `reversibility`, `owner`, `disconfirmation`, and `decision_effect` when available. Use distinct records for conflicting interpretations around shared evidence. The runtime detects graph relationships, groups explicitly linked variants, and keeps each locator. It cannot infer author motivations or verify premise extraction or source independence.

- [HM Treasury Magenta Book, scoping and theory of change](https://www.gov.uk/government/publications/the-magenta-book/magenta-book-central-government-guidance-on-evaluation-html)
- [NASA Systems Engineering Handbook, sections 4.1 and 6.8](https://www.nasa.gov/wp-content/uploads/2018/09/nasa_systems_engineering_handbook_0.pdf)
