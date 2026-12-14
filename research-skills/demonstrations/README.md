# Integrated research demonstrations

All cases use fictional organizations, events, sources, and participants. The
runner performs real local searches, extractions, graph reconstruction,
validation, and scoring over the supplied materials. Trial outcomes and timing
estimates in the intelligent-workflow example are authored simulation values.

| Demonstration | Decision it supports | Evidence |
|---|---|---|
| [Historical research intelligence](historical-archive/README.md) | How much can an older study tell us about routing now? | Historical report and copy, queue CSV, partial caption file, and access policy |
| [Enterprise workflow reconstruction](enterprise-work/README.md) | Would an acknowledgment step improve handoff after a timeout? | Prescribed routine, observed exception, competing retrospective accounts, and queue state |
| [Intelligent enterprise workflow](intelligent-workflow/README.md) | Does a synthetic assistant case justify expansion? | The reconstructed workflow, checkpoint observations, and matched simulated scenarios |

Run all three from the library root.

```bash
python3 tools/run_demonstrations.py
python3 tools/run_demonstrations.py --output-dir /tmp/research-skills-demonstrations
```

Both runs read the checked-in fixtures. The first refreshes the retained
outputs. The second writes a separate copy for verification. Each directory's
`outputs/run-record.json` contains the actual host, timestamp, operations,
artifact version hashes, runtime measurements, and check outcomes. The last
example consumes the work model produced by the second in the same invocation.
