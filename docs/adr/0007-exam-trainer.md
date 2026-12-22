---
id: 0007
title: Build exam trainers as a skill with a local web page
status: accepted
date: 2026-01-01
supersedes:
superseded_by:
---

# 0007: Build exam trainers as a skill with a local web page

## Context

Learning for an exam needs recall and graded written answers, which a static note cannot give.

## Decision

The skill `exam-trainer` turns course material into bullet points plus a small local server and page (`scripts/server.py`, `assets/index.html`) that grades written answers in percent through one stateless model call per answer and repeats weak topics. Course content lives outside the vault.

## Consequences

Easier: a repeatable way to build a trainer per course. Harder: grading quality depends on a checkable rubric per topic, which the author of the material must supply.
