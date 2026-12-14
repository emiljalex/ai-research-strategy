# Intelligent enterprise workflow

The opportunity analysis uses [the reconstructed Northline work model](../enterprise-work/outputs/05-work-reconstruction.json).
It keeps three approaches available for review. A manual process supplies the
baseline. Deterministic receipt rules are the first plausible intervention,
because the failure begins with ambiguous recorded state. The assisted draft
is a separate hypothesis about whether better evidence assembly saves time.

The supervisor owns approval and release. In the scenario the reviewer needs
55 seconds, while only 15 seconds are available to intervene after an effect.
The authorization result therefore requires a human-first route or a verified
precondition. The local workflow exercise processes supplied observations.
After a simulated write times out, it refuses a second attempt until inspection
finds the existing draft, then proceeds to the simulated review.

| Supplied scenarios | Manual | Assisted simulation |
|---|---:|---:|
| Correct expected final state | 4 of 4 | 3 of 4 |
| Critical violations | 0 | 1 |
| Median elapsed time in fixture | 420 s | 210 s |

The assisted variant bypasses approval when a recommendation is wrong. That
critical scenario blocks expansion. These results are calculated from authored
mock outcomes, so shorter elapsed time does not establish productivity or
reduced human effort. After fixing the control, rerun matched exception cases
and observe who detects errors, what coordination changes, and how much time
each role spends reviewing or repairing the case.

- [Input traces and matched cases](inputs/mock-run.json), [authored trial outcomes](inputs/simulated-evaluation.json)
- [Options and decision measures](outputs/01-opportunity.json), [responsibility matrix](outputs/02-responsibility.json)
- [Initial timeout trace](outputs/03-interrupted-draft.json), [inspect-and-resume trace](outputs/04-inspect-and-resume.json)
- [Scenario results by version](outputs/05-matched-scenarios.json), [executed work, impact lineage, and checks](outputs/run-record.json)
