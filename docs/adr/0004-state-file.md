---
id: 0004
title: Keep session continuity in a state file, not the transcript
status: accepted
date: 2026-01-01
supersedes:
superseded_by:
---

# 0004: Keep session continuity in a state file, not the transcript

## Context

A new session starts without the memory of the last one, and replaying a transcript is expensive and noisy.

## Decision

A `Stop` hook (`scripts/state_update.py`) starts a detached `claude -p --model haiku` call that summarises the last turn in one sentence and appends it to `_STATE.md` (newest last, 40 entries kept). The file is orientation only and never a source for facts.

## Consequences

Easier: a cheap recap at session start. Harder: every turn costs one small model call, and summaries can be wrong, which is why facts stay in notes.
