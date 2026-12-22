---
id: 0005
title: Generate a compact graph index for session start
status: accepted
date: 2026-01-01
supersedes:
superseded_by:
---

# 0005: Generate a compact graph index for session start

## Context

Reading every note at session start wastes tokens and still misses structure.

## Decision

`scripts/build_graph.py` writes `_GRAPH.md` with path, type, status, tags and outbound links of every note plus the active projects and goals. Hooks on `SessionStart` and after `Write`/`Edit` rebuild it. `scripts/build_graph_dot.py` can render the same data with Graphviz on demand.

## Consequences

Easier: cheap orientation. Harder: the index is only as good as the frontmatter, and a note without `type` shows as `?`.
