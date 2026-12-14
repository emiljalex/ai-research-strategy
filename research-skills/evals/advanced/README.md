# Advanced research benchmark

Twenty skills each have a routine, complex, expert and adversarial case.
Levels 1–2 are [development cases](development/tasks.json). Levels 3–4 form
the separate [held-out partition](held-out/tasks.json). The case authors retain a distinct evaluator rubric. Local
execution prepares the modeled task from an allowlist of fields. It supplies
source material and any prepared input, with no expected results or grading
criteria in the execution workspace. For a future unseen trial, preserve
these bytes for regression and create a new independent held-out partition.
The skill authors also authored these challenge cases. Their candidate
familiarity limits generalization even though the executing model's input
excludes answer keys.

```sh
shasum -a 256 -c evals/advanced/frozen.sha256
python3 tools/advanced_eval.py runtime --output /tmp/advanced-runtime.json
```

Runtime cases test explicit observable rules. The other cases require
method judgment. The scores from one do not substitute for the other.

## Comparative protocol

The pinned native model and reasoning setting were identical across fresh
read-only Codex sessions. A received the task and sources. B received an
additional strong task-specific method scaffold. C received the bundled
0.1.2 skill and its companion. D received the refined candidate. I received
the refined instructions alone, and R added the method references. Sources,
questions and response budget were shared. The skills could load their
components and call local Python. All arms had an ordinary local shell.

Five expert or adversarial tasks received all four conditions. Two of those
also received I and R. An output extractor retained task answers, observable
file and shell actions, reported token use and elapsed time. It omitted
model reasoning events. Two independent model assessors saw randomized
answers and the fixed case rubrics before the condition key was applied.
Each criterion used 0 for absent or materially wrong, 1 for partial and 2
for complete. Critical omissions retain their own flags and assessor notes.
The scores are provisional, and human correction time and actual operating
cost were unmeasured.

Condition C used the verified 0.1.2 repository, the latest working
checkpoint before this iteration. The user-named 0.1.1 release was verified
and reconstructed separately. To rerun arm C from a portable candidate,
place the archived 0.1.2 ZIP and its existing SHA256SUMS-0.1.2 file under
the extracted project's releases directory. Native execution logs preserve actual
command behavior, including cases where a model reads instructions without
running the utility. The arm denotes resources offered, not necessarily
resources used. The comparison has one response per task and condition,
so case-to-case variation does not estimate stochastic repeatability.

[Baselines and reconstruction](results/baselines.json),
[0.1.2 rules replay](results/advanced-runtime-0.1.2.json),
[0.2.0 rules replay](results/advanced-runtime-0.2.0.json),
[blinded answers](results/blind-panel.json),
[condition summary and disagreements](results/native-summary.json)

## Additional method-only transfer

The 20 cases outside the executable projections and matched native sample
were answered in two separate delegated batches. Each agent received only
its stimuli and matching package guidance. A different model reviewer scored
the answers against the frozen criteria. This covers all 80 tasks across
the three modes. It adds no independent human judgment or trials under the
native comparator conditions. [Results and exact bindings](results/transfer-summary.json)
