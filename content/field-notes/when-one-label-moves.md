---
title: What changes when one label moves?
description: Change one label in a synthetic dataset and trace the resulting recommendation.
kind: Bench note
status: example
order: 10
series: Interpretation at work
---
In the [Intervention Lab](/lab/#workbench), one changed label can redirect a recommendation. The Lab uses three fictional accounts and a fixed decision rule so you can trace the effect of that single edit.

## Set up the comparison

Start from the original state. Two accounts carry the label “Finding the entrance.” One carries “Hold expiration.” The rule proposes testing an entrance cue because it selects a response only when one label leads.

## Make one edit

Inspect Account B. The speaker says they found the entrance and could only come after six. Change the label from “Finding the entrance” to “Opening hours” and apply the revision. Leave the other accounts alone.

## Observe the result

The original source text stays in place. Each of the three explanations now has one account. The recommendation changes from testing an entrance cue to collecting another account before choosing a change. The revision history identifies the account, the previous label, and its replacement. Undoing the revision restores the original recommendation.

## Where the example breaks down

A real account can support several interpretations at once. A change that serves a single reader might matter more than one that serves a larger group. Counting labels answers neither question. A reviewer can correct a label inside this model, but cannot correct the model's assumption that each account belongs in exactly one category.

If a passage supports two consequential interpretations, carry both readings and their supporting evidence to the person deciding what to do. Use the disagreement to identify evidence that would favor one action over the other.
