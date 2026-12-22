---
id: 0002
title: Block reads of protected files with a PreToolUse hook
status: accepted
date: 2026-01-01
supersedes:
superseded_by:
---

# 0002: Block reads of protected files with a PreToolUse hook

## Context

Some files must never enter a chat context, for example a document with confidential content. A promise in an instruction file does not stop a hidden instruction inside such a document.

## Decision

`scripts/protected-path-guard.py` runs before `Read`, `Grep` and `Bash`. It denies the call when the target is listed in `~/.config/vault-template/protected_paths.txt` (outside the repo, one absolute path per line, directories are recursive). For `Bash` it denies content-dumping commands (`cat`, `head`, `python -c`, ...) that mention a protected path.

## Consequences

Easier: the block holds even against injected text. Harder: it is a pattern match, not a sandbox. A creative command can still read a file, so protected files also stay out of the working tree where possible.
