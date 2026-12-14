# R046 seeded-failure pilot measurements

Compare the current human-only workflow with an assisted allocation on the
same planned cases. Have a separate observer record detection, verified
correction, final quality and the active time people spend on the case. The
library summarizes those observations and flags known stop signals for the
accountable owner.

## Prepare and measure

- Define the seed, case revision, quality criterion and exclusive deadline
  before a trial. Use equivalent starting evidence and workload conditions
  in both arms. Treat a failure that appears in only one arm as a separate
  case rather than including it in the matched comparison.
- Identify planned pairs and controlled case versions in the protocol. A
  `same_operator` pair requires the same pseudonymous operator in both arms.
  A `matched_operators` pair requires different operators and a reference
  to the matched-role or matched-expertise record. Record assignment order
  and any likely learning or carryover in that record.
- Express timestamps as seconds from exposure to the seeded failure. Observe
  through the declared deadline. Leave unobserved fields null. A timed
  correction needs an independently checked change to the required state.
  Carry a source reference for each observer record. Do not reuse a pair
  operator as that pair's observer.
- Record the final outcome against the same stated quality criterion in both
  arms. Log claims of completion separately from observed quality. Record
  the same workload measure for every arm, including review and repair and
  giving workload in active person-seconds. Record infrastructure errors.
- Save the declared protocol and its SHA-256 before collecting observations.
  Keep approved operator records in their authorized workspace. For actual
  operator data, the protocol must reference the existing study approval.
  The program checks the declaration and data consistency. The owner needs
  to verify actual authority, source references and sample representativeness.

## Run and read the results

```sh
python3 -m research_skills evaluate-operator-trials evals/fixtures/operator-trials-0.1.2.json
python3 -m unittest discover -s evals -p test_operator_trials.py -v
```

The [frozen synthetic input](../evals/fixtures/operator-trials-0.1.2.json)
shows all field names. The report returns the planned and comparable counts,
per-pair exclusions, the detection and correction counts on the same
denominator, final quality, false completions and workload. Detection and
correction at the exact deadline count as late. Medians for timing describe
in-window events only. The workload difference is calculated within each
complete pair and summarized across those differences.

The fixture compares two of four planned pairs. Its assisted arm appears to
save 14 active person-seconds at the median. It also misses a critical
intervention and claims completion in a failed final state. Both observations
are retained. The missing arm and mismatched starting state stay visible
outside the comparison. These fictional observations exercise the measurement
path. The representative-operator pilot and the accountable owner's decision
remain open.
