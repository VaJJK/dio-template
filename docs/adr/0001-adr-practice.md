---
id: 0001
title: Record architecture decisions as ADRs
status: accepted
date: 2026-01-01
supersedes:
superseded_by:
---

# 0001: Record architecture decisions as ADRs

## Context

Tooling in this repo (hooks, scripts, skills, security boundaries) changes over time, and chat history is not a readable record of why.

## Decision

Each real architectural call gets one file in `docs/adr/` (Nygard/MADR-lite, template in `template.md`). Accepted ADRs are immutable. A changed decision gets a new numbered file and `superseded_by` on the old one. `scripts/build_adr_index.py` regenerates `docs/adr/README.md`.

## Consequences

Easier: finding the reason behind a rule. Harder: a small writing cost per decision, and the rule about what counts as architectural needs judgement.
