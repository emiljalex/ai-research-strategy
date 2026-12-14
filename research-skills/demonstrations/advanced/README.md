# Advanced research projects

Alder is a fictional enterprise service desk. Its field notes, survey digest,
archived interview summary, case records and replay outcomes are authored
fixtures. The NYC 311 aggregate is public administrative evidence used to
examine transfer and measurement. No participant evidence was reconstructed
from the public data.

```sh
python3 tools/run_advanced_projects.py --output-dir /tmp/alder-research-run
```

The run retains twelve artifacts with operation names, skill IDs, input and
output hashes and evaluated invariants. The original three demonstrations
remain regression fixtures. The local runner takes no actions in a real
service system. [Retained run](outputs/run.json)

## A. Enterprise research intelligence

**Decision.** Should Alder keep manual dispatch, pilot deterministic receipt
checking, or try contextual drafting for human review?

The archive contains 400 synthetic case rows, field notes, a short voluntary
survey result, a legacy report and its duplicate, and a public comparator.
The older report addressed typical day-shift cases. It lacks recruitment
detail and evening or receiver coverage. Later notes document an invisible
permit hold, a phone fallback, a second ledger and incompatible retrospective
explanations. None supplies a representative failure rate.

| Fictional observation window | Routine receipts | Exception receipts | All receipts |
|---|---:|---:|---:|
| Manual | 128/160 (80%) | 12/40 (30%) | 140/200 (70%) |
| Assisted | 36/40 (90%) | 64/160 (40%) | 100/200 (50%) |

Both strata improved descriptively while the unadjusted rate fell. The
exception share increased from 20% to 80%. Check assignment, timing and
staffing before interpreting the reversal as causal. The 12/15 volunteer
ratings measured ease of entering a request. Keep that measure and its
denominator separate from verified receipt. [Archive packet](outputs/A01-archive-packet.json),
[stratified observations](outputs/A02-stratified-receipt-calculation.json),
[joint display](outputs/A03-mixed-method-review.json)

The NYC 311 aggregate has eight cells covering 30,218 requests in four
reported categories in January 2024 and January 2025. A present closed-date
field describes an administrative state at retrieval. It does not establish
receiving acknowledgment, comparable follow-up time, or city service
quality. [Saved aggregate and query](inputs/nyc311-aggregate.json),
[transfer check](outputs/A04-transfer-assessment.json),
[NYC dataset](https://data.cityofnewyork.us/Social-Services/311-Service-Requests/erm2-nwe9)

**Recommendation.** Pilot a separate receiver-confirmed state and align cases
by type and exposure. Pair clocks and receiver records to measure delay.
Sample late and missing acknowledgment separately. An operational rollout
requires an outcome measure beyond queue closure.

## B. Complex work reconstruction

**Boundary.** Intake through verified disposition or explicit hold. The
formal procedure ends at software closure. The observed fictional work
includes a phone fallback, an off-system permit hold and readback into an
alternate ledger. The reconstructed edges retain unknown receiving actions
and the missing vendor perspective.

The F4 accounts propose a missing reference and an unusual damage code.
The recording starts after the decision, and clock alignment is unknown.
Recover the before-decision screen and matched receiver record before
choosing which explanation to support. Ask the affected roles what they saw
at the time. Design any new acknowledgment step around receiving workload.
[Cognitive work](outputs/B01-cognitive-work.json),
[work reconstruction](outputs/B02-work-reconstruction.json),
[system map](outputs/B03-sociotechnical-map.json)

## C. Intelligent system design

**First experiment.** Keep authorization with the on-duty supervisor. Add a
reversible receipt state and test a read-only drafting variant once
permission and receipt controls work. A draft may organize versioned
evidence and flag uncertainty. A reviewer with 55 seconds of work in a
15-second intervention window cannot provide effective post-action control.

| Operating model | Scripted scenarios passed | Failure in the fixture |
|---|---:|---|
| Manual | 3/4 | Shift-change handoff |
| Deterministic receipt rule | 4/4 | None observed in these four scripts |
| Human-reviewed draft | 2/4 | Critical approval bypass and shift-change handoff |

The replay distinguishes an ambiguous timeout from verified absence and
reconciles the existing draft through readback. The outcomes are authored
fixtures and evaluate the scorer and method boundary. Real receipt quality,
reviewer burden, latency and exception recovery need observed trials. Stop
on an unauthorized effect or concealed critical error.
[Alternatives](outputs/C01-intervention-options.json),
[responsibility](outputs/C02-responsibility-and-latency.json),
[checkpoint](outputs/C03-timeout-checkpoint.json),
[recovery](outputs/C04-readback-interpretation.json),
[scenario audit](outputs/C05-counterfactual-replay.json)

## Public source and permitted handling

NYC's Open Data FAQ and technical standards describe open-data use without a
dataset licensing requirement, under the city and portal terms. This
project uses the official dataset and attributes the City. The query
aggregated server-side across years, agencies and four request categories.
It returned only counts, suppressing groups below 25. It fetched no
request-level data, addresses, names, coordinates or free text. The saved
result and query digest support offline replay. The source can change after
retrieval. [NYC Open Data FAQ](https://www.nyc.gov/opendata/get-started/FAQs),
[portal terms](https://data.cityofnewyork.us/stories/s/Terms-of-Use/k9k7-3cje/),
[technical standards](https://opendata.cityofnewyork.us/wp-content/uploads/NYC_OpenData_TechnicalStandardsManual.pdf#page=6)
