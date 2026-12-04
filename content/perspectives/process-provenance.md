---
title: Process provenance in AI-enabled research
description: Preserve the steps between a source, an interpretation, and a decision so a team can revisit the work after something changes.
kind: Systems proposal
status: published
order: 85
---
A citation can take a researcher back to a transcript. A different question arises when a recommendation changes after an analyst revises an inclusion rule. Which records entered the analysis, which interpretations depended on them, and which decision owners need to look again?

## Three different histories

**Data provenance** records where evidence came from, its version, the collection context, and the permissions attached to it.

**Process provenance** connects those records to the observable work performed on them. That includes a sampling rule, an analysis run, the coding scheme, an alternative interpretation, and the person who reviewed it.

**Decision provenance** tracks the alternatives still open, who had authority to choose, what they agreed to do, and what happened afterward.

## A place in the system

Imagine a research assistant retrieves accounts for a defined population, a second assistant classifies the material, and a researcher checks exceptions. Every handoff can retain its input versions, the operation performed, the responsible actor and the output. A stored dependency then gives the team a way to find which downstream claims require another look after a correction.

That design leaves important questions open. Who may revisit the source? Which dependencies merit retention? Can a reviewer reproduce the selection? Observable operations and explicit human decisions supply the material for this approach. Recording private participant material indiscriminately would create a different problem.

## What has precedent

Qualitative audit trails and methodological memos already preserve analytical decisions. W3C PROV supplies a model of entities, activities and agents. The question for contemporary tools is whether that information survives across workspaces and agent handoffs, and whether a team can use it when evidence changes. This is an architectural proposal. [Read the W3C PROV overview](https://www.w3.org/TR/prov-overview/)

## Try it on a small decision

In the connected-evidence exercise, withdraw one source and inspect which interpretation loses support. In the Intervention Lab, change a label and trace the effect through a deterministic rule. Together they distinguish a revision to the evidence available from a revision to the interpretation of that evidence.

[Open the connected-evidence exercise](/methods/connected-evidence/)

[Trace a changed interpretation](/lab/#workbench)
