# AI Research Skills Library

The AI Research Skills Library brings research methods, reusable evidence and strategic decisions into the same workflow. It is part of [AI Research Strategy](https://airesearchstrategy.com), where Craft covers research practice, Systems covers infrastructure, and Influence covers research's role in decisions.

A skill combines a method, a structured handoff, evidence and permission rules, and an example. The 36 implemented packages also have Python companions. You can inspect what each helper accepts, run it on the same inputs, and check the result against the original evidence. Use skills on their own for focused questions or combine them when decisions depend on several kinds of evidence.

**Version 0.3.0 includes 76 specifications across ten methodological domains.** Thirty-six have a Prototyped implementation. The other 40 are Specified. Prototypes have bounded technical evidence and still need practitioner evaluation for consequential work.

- [Browse all 76 skills](catalog/skill-index.md), with a specification and an implementation status for every skill.
- [Download the full library or an individual skill](https://github.com/emiljalex/ai-research-strategy/releases/tag/research-skills-v0.3.0). Individual ZIPs contain the instructions, method notes and examples. The full library contains the shared Python companions and tests.
- [See installation and host evidence](docs/installation.md) for Codex, Claude Code, Claude and ChatGPT.
- [Follow four research workflows](demonstrations/expansion/README.md), with source inputs, intermediate artifacts and decision briefs.

## Start with one decision

Clone this repository and enter `research-skills/`, or unpack the versioned library and open its root. Python 3.10 or later runs this fictional example without a model or external service.

```sh
python3 -m research_skills route "Frame the decision before we interview"
python3 -m research_skills run R001 skills/rs-001-decision-first-research-architect/assets/example.json
```

Open the [R001 specification](specifications/individual/R001.md) and [skill instructions](skills/rs-001-decision-first-research-architect/SKILL.md). Inspect the returned decision, evidence gaps and review points. Bring your own materials only when you have authority for the intended purpose and audience.

## Evidence and limits

The publication copy preserves the 0.3.0 regression suite, 108 handbook cases, nine original held-out checks and 64 new benchmark tasks. In a three-task comparison, a strong conventional prompt and the full skill workspace reached the same scoring ceiling. Full-workspace trials used 6.4 times the median reported input tokens and 1.8 times the elapsed time. Those trials used synthetic materials and measure a narrow sample. The [validation report](docs/report-0.3.0.md) and [pilot review packet](pilot/priority-0.3.0.md) distinguish observed behavior from decisions that still require human judgment.

The [handbook guide](specifications/handbook/guide.md) explains the method and evidence levels. The [source appendix](specifications/handbook/appendices.md) identifies the references coded in the individual specifications. See [publication scope](docs/publication.md) for retained evidence and licensing status, and [contribution guidance](CONTRIBUTING.md) for reproducing or proposing a change.
