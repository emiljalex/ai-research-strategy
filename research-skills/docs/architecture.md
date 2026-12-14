# Architecture and contracts

The handbook owns research intent and acceptance criteria. The authoritative
package files live in `skills/`. The registry distinguishes handbook
relationships from execution prerequisites. Relationships can be cyclic.
Prerequisites explain normal evidence preparation and may be skipped when the
caller already has an equivalent, verified artifact. Activate only the needed
skills. A local Python companion makes repetitive checks reproducible.

```mermaid
flowchart LR
    A[Authorized originals] --> B[Local import]
    B --> C[Versioned sources and locators]
    C --> D[Auditable evidence and claims]
    D --> E[Research or workflow analysis]
    E --> F[Methodological review]
    C --> R[Observable run record]
    D --> R
    E --> R
```

## Source and evidence

[Evidence contract](../shared/schemas/evidence-1.0.0.schema.json) defines the
portable wire fields. The local validator checks the relationships and the exact
quotation. Each source is identified by `id` plus `version`. Its study,
capture context, original hash, text hash, method and retention can travel as
metadata. If preserved bytes differ, assign a new version and point to the
version superseded. Compare byte and text fingerprints for different purposes.
Identical exports or declared origin groups count once for support when origin
is established. A hash does not establish sampling independence.

A locator uses Unicode code-point offsets `[start, end)` into the exact
stored extracted text. Map it to the manuscript paragraph, slide, cell, PDF
page, caption or range recorded by the importer where available. Record
observations, verbatim quotations, paraphrases, reported action and analyst
interpretation with different kinds. A historical report remains report-level
evidence. A structured claim keeps support and challenges in separate fields.
Use unknown, unavailable and unresolved carefully. Give unresolved contradictions
an evidence request and a review owner.

A caller supplies a trusted principal and approved purpose from its governing
workspace. Files are read only from explicit authorized manifest entries,
before parsing. Missing authority fails closed. Pass the appropriate policy
through permitted derivatives and make an explicit judgment before exporting
retrieved excerpts or generated claims. The local library does not authenticate
the supplied principal or replace host access control, handling procedures or
underlying data authority. Restricted filenames may be sensitive. Keep the
manifest itself private according to its source policy.

## Run and handoff

Use [run contract 1.0.0](../shared/schemas/run-1.0.0.schema.json) for source and
artifact version references, observed transformations, errors, actors,
observable rationale, and named review state. The runtime envelope returns
`skill_id`, `implementation_version`, `contract_version` and `result`.
Present that result with the input and applicable access metadata. Consumers
receive the required subset explicitly. The demonstration runner shows stable
handoffs and replay against local fixtures. For a mismatched contract version,
stop and migrate a verified copy. For an interruption, inspect actual outputs
before retrying any operation with effects.

Python commands take one UTF-8 JSON input and emit JSON on stdout. Invalid
arguments and incompatible contracts return exit status 2 with an error on
stderr. Use an isolated output path and keep the earlier artifact until validation.
See each package for input shape and decisions retained for the researcher.
Reference values use addresses within the authorized dataset, never a model's
private reasoning.


## Wave 8 integration

R057 stores typed edges as JSON alongside versioned source records. Each edge
requires its own permission, provenance, assertion and endpoints. The helper
reports alias conflicts, linked samples, exact-text duplicates and downstream
correction impact. R061 remains lexical by default and offers opt-in hybrid
retrieval using authorized aliases, documented relationship traversal and
metadata filters. Retrieval keeps offsets and does not materialize an index of
restricted text.

R019 accepts competing explanatory hypotheses with explicit conditions,
support, counterevidence and a distinguishing observation. R013 produces
codebook-based retrieval and review aids; R014 develops reflexive interpretations;
R015 compares cases at a defined level; R018 applies declared behavioral group
rules. The stages preserve the distinct analytical role of each output.

R070 proposes skill choices from bounded intent rules. An executable stage
graph carries permissions, source versions, unique local artifacts, typed
handoffs and a context budget. Independent pure stages may run concurrently.
High-rigor plans include methodological challenge upstream of a human gate.
Receipts bind observed input/output fingerprints and recheck scope on replay.
They document computation and never grant permission. [Execution contract](../skills/rs-070-research-agent-orchestrator/references/methodology.md)
