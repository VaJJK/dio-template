---
id: 0003
title: Allow pushes to local remotes only
status: accepted
date: 2026-01-01
supersedes:
superseded_by:
---

# 0003: Allow pushes to local remotes only

## Context

The vault holds personal data. An accidental push to a public host cannot be undone, and an agent may run `git push`.

## Decision

Three layers: `Bash(git push:*)` is denied in `.claude/settings.json`. `scripts/git-safe-push.sh` is the sanctioned way to push and hard-blocks known public hosts. `.githooks/pre-push` runs the same check for every pusher, human or agent (enable with `git config core.hooksPath .githooks`). Local paths, private-network addresses and hosts in `.claude-git-remote-allowlist` pass. A public host cannot be allowlisted. The hook and the allowlist are in the `Edit`/`Write` deny list.

## Consequences

Easier: one place that decides what is a safe remote. Harder: `--no-verify` skips the hook, so the deny rule and the review of `core.hooksPath` still matter.
