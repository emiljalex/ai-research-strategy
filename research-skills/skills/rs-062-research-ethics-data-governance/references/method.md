# Research Ethics & Data Governance methods

Supply `purpose`, `principal`, and `sources` with versioned IDs and declared policies. Sources can omit text. For a new external processor include `processor` as a stable ID and require an explicit match in source policy `processors`, in addition to purpose and principal. Supply `quasi_identifiers` as marker names such as 'unique role', 'small location', or 'distinctive incident'. The utility reports counts and review requirements.

For withdrawal, pass `withdrawn_ids` and `tracked_derivatives`, each derivative consisting of an `id` and a list of `inputs`. Traverse extracts, summaries, indexes, exports, and repository records that the owner has actually inventoried. Pass `dispositions` as records of derivative `id`, `status` (pending, restricted, removed, rederived, blocked), and a `receipt` or blocker reference. Use the utility’s impact map to assign owners. The owners confirm permission, validate receipts, and execute authorized disposition actions.

In a worked example, a redacted transcript describes the only worker with an unusual role at a particular site during a unique incident. Flag the combination, compare it against plausible background knowledge, and generalize the details or restrict use. Require explicit processor clearance even if original internal use was approved.

Method sources: NIST describes minimization by authorized purpose and the risk that ostensibly de-identified data can be re-identified. Use the controls to inform an institutional review, including any applicable legal duties. [NIST minimization glossary](https://csrc.nist.gov/glossary/term/minimization), [NISTIR 8053, De-Identification of Personal Information](https://www.nist.gov/publications/de-identification-personal-information)
When evaluating proposed disclosure, supply `audience` and the source's
explicit `policy.audiences` allowlist. An absent audience policy leaves
permission pending. An explicit allowlist that excludes the recipient
blocks disclosure. For a policy that states `retain_through`, use an
authorized `as_of` civil date in YYYY-MM-DD format. Reuse after that date
is denied. If the review date is unavailable, ask the owner to confirm the
scope. Treat the approved operator, permitted recipient, purpose, date, and
processor as separate checks. These inputs are policy declarations to the
local R062 gate. The owner must verify their authority and enforcement in the
storage, retrieval, and export systems.
[NIST Privacy Framework](https://www.nist.gov/privacy-framework)
