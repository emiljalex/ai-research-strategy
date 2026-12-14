# Enterprise workflow reconstruction

Northline's returns lead must decide whether to pilot explicit receiver
acknowledgment after routing exceptions. The purpose is to know who received
the disposition, including when the routing API gives an ambiguous status.

| What happened in scenario N22 | Basis | Design consequence |
|---|---|---|
| Procedure prescribes direct routing for routine cases. | SOP §4 | Keep the routine path visible as a comparison. |
| The analyst escalated to a supervisor, then contacted the warehouse by phone after the API timeout. | Observations 00:16–00:31 | Preserve the manual fallback and who initiates it. |
| The queue displayed a complete status. The intervening receiving activity was unobserved. | Observation gap 00:32–00:49, queue 00:50 | Give receipt its own state and verify it with the receiving role. |
| Supervisor attributed the escalation to unusual damage. Dispatch attributed it to a missing carrier reference. | Debrief §2 and §4 | Elicit decision cues while replaying several matched cases. |

Before a pilot, confirm the warehouse perspective and ask the process owner who
can close a return before receipt. Gather matched dispatch and receiving records
to distinguish automatic closure from a genuine handoff. Check whether an
acknowledgment improves dispatch visibility at the cost of extra work for
receivers during rush periods. The proposed effect of time-to-close incentives
remains a hypothesis.

- [Field materials and locators](inputs/case-log.md), [structured event graph](inputs/events.json)
- [Research decision and plan](outputs/01-decision.json), [evidence](outputs/02-evidence.json), [domain brief](outputs/03-domain-brief.json)
- [Conflicting cognitive incident accounts](outputs/04-cognitive-demands.json)
- [Work model and unknown transitions](outputs/05-work-reconstruction.json), [system and intervention map](outputs/06-system-map.json)
- [Executed work, impact lineage, and checks](outputs/run-record.json)
