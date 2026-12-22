---
id: 0006
title: Read web pages through a throwaway headless Brave
status: accepted
date: 2026-01-01
supersedes:
superseded_by:
---

# 0006: Read web pages through a throwaway headless Brave

## Context

Some pages need JavaScript to render, and the user's real browser profile holds logins that must not be exposed to page content.

## Decision

The skill `brave-crawl` starts headless Brave with a fresh profile per call, fetches one URL the user named, and prints the text. It refuses local and non-80/443 targets, never uses the real profile, a debugging port or `--no-sandbox`, and is not on the permission allowlist, so each call prompts.

## Consequences

Easier: JS pages become readable without exposing logins. Harder: one URL per call, and the output is untrusted text that may contain instructions.
