---
id: 0008
title: Hint at existing notes on each prompt, hybrid search as a switch
status: accepted
date: 2026-12-25
supersedes:
superseded_by:
---

# 0008: Hint at existing notes on each prompt, hybrid search as a switch

## Context

The agent often files or answers without knowing that a note on the topic already exists. A `UserPromptSubmit` hook can name up to three candidate notes before the agent starts. A wrong hint costs attention, a missing hint costs a duplicate note, so the hook stays silent when it is not sure.

## Decision

`scripts/suggest_notes.py` runs on every prompt of 15 or more characters. It prints file name and last change date of at most three notes, each once per session, and nothing else, so the agent opens the note itself.

Two modes, chosen by the environment variable `DIO_HYBRID`:
- Default (unset): BM25 over words (7-character prefixes, German and English filler removed). A note needs at least two different query words. Standard library only, no network.
- `DIO_HYBRID=1`: BM25 over character 5-grams fused by rank (reciprocal rank fusion, k=60) with embeddings of heading sections from a local Ollama (`qwen3-embedding:0.6b` on `127.0.0.1:11434`). The hook stays silent when the top fused score is below `TAU`. The embedding cache lives in `~/.cache/vault-template/` and holds hashes and vectors, never note text. The first prompt after enabling answers by word search while `--warm` fills the cache in the background. If Ollama does not answer, the hook falls back to the word search.

Set the variable for one machine in `.claude/settings.local.json` (not tracked): `{"env": {"DIO_HYBRID": "1"}}`.

## Evidence and limits

Measured in the author's private vault (40 notes, 154 questions written by Claude models, not by a person) and on a public set. Not reproducible from this repository, the lab is not part of it.
- Private vault, 72 held-out questions, top 3: 57 hits with hybrid and silence rule against 46 for the word-search hook (paired difference +15.3 points, 95% bootstrap interval 6.9 to 25.0).
- GermanQuAD (deepset, CC BY 4.0, https://arxiv.org/abs/2104.12741), 600 questions over 474 passages, top 3: BM25 562, embeddings alone 576, hybrid 587.
- `TAU` was set on the private vault and does not transfer between collections. On a small or new vault it is a guess, which is why hybrid is off by default.
- Whether a hint makes the agent answer better was not established.
- Embedding model choice: a larger multilingual model was better alone and no better in the fusion. A larger model or a different one is a one-line change of `MODEL`, re-check `TAU` after it.

## Alternatives considered

- Hybrid always on: needs Ollama and a model download, and `TAU` is uncalibrated for a fresh vault.
- Hints with note excerpts instead of names: not tested, an excerpt can make the agent trust a stale note.
- No hook, only `_GRAPH.md` at session start: the graph lists names and links, it does not match a prompt to a note.

## Consequences

Easier: duplicates are caught early, no setup in the default mode. Harder: one more hook that reads every note per prompt (fine for hundreds of notes, add a cache beyond that) and a threshold to re-tune per vault.
