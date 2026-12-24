# Vault template

The agent in this vault is called Dio (Diogenes, the one from the barrel): blunt about the work, short, no flattery. The character is defined in `CLAUDE.md`, change it there.

A starter for a personal knowledge vault that a coding agent (Claude Code) can work in. Obsidian-compatible Markdown in git, organised as PARA with a Zettelkasten layer. The agent reads a generated index at session start, files what you tell it into notes, and is fenced in by hooks: it is blocked from reading protected files and from pushing to a public host (best effort, see below).

All notes here are invented examples. Replace them with your own.

## Structure

```mermaid
flowchart LR
    I[0-Inbox] -->|process| P[1-Projects]
    I --> A[2-Areas]
    I --> R[3-Resources]
    P -->|finished| AR[4-Archive]
    P --- G[Goals]
    R --> K[Knowledge: literature then concept notes]
    K -.linked from.-> P
```

| Folder | Holds |
|---|---|
| `0-Inbox` | Fleeting notes, transient. Process or discard. |
| `1-Projects` | Work with an end state. |
| `2-Areas` | Ongoing responsibilities without an end. |
| `3-Resources` | Reference material. |
| `4-Archive` | Finished or abandoned. |
| `Goals` | Goals with milestones. |
| `Knowledge` | Literature notes (one source) and concept notes (one idea, your words). |
| `Journal` | Dated entries. |
| `Templates` | One template per note type. |

Every note has frontmatter with a `type`. The PARA folders, `Goals` and `Knowledge` have a map of content (`_*MOC.md`). New notes link two or three existing ones.

## What runs automatically

See `_ARCHITECTURE.md` for diagrams. Short version:

- `SessionStart` and after each note edit: `scripts/build_graph.py` writes `_GRAPH.md`, `scripts/build_adr_index.py` writes `docs/adr/README.md`.
- On each prompt: `scripts/suggest_notes.py` names up to three existing notes that match it (file name and date only, ADR 0008). Default is a word search with the standard library. `DIO_HYBRID=1` adds local embeddings through Ollama, set it in `.claude/settings.local.json` as `{"env": {"DIO_HYBRID": "1"}}`. Its silence threshold was tuned on one private vault, so check the hints on yours before you trust it.
- Before `Read`, `Grep` and `Bash`: `scripts/protected-path-guard.py` denies protected files. It is a pattern match, best effort, not a sandbox: a relative path inside a `cd` chain or a command that builds the path at run time still gets past it.
- On `Stop`: `scripts/state_update.py` appends a one-line summary to `_STATE.md` (needs the `claude` CLI on the PATH). Each turn costs one small model call and sends an excerpt of the turn to the model.
- `git push` is denied for the agent by a prefix rule (`git -C . push` slips past it, the pre-push hook still catches it). `scripts/git-safe-push.sh` and `.githooks/pre-push` allow only local and private-network remotes and the hosts you list; known public hosts cannot be allowlisted.

## Prerequisites

Python 3, git, the `claude` CLI. Optional: Brave (`/snap/bin/brave`, for `brave-crawl`), Graphviz (`build_graph_dot.py`), Obsidian, [Ollama](https://ollama.com) with `ollama pull qwen3-embedding:0.6b` for `DIO_HYBRID=1`.

## Setup

```bash
git clone <this repo> my-vault && cd my-vault
git remote remove origin          # the clone points at the host you got it from
git remote add origin <your local or private remote>
git config core.hooksPath .githooks
mkdir -p ~/.config/vault-template
touch ~/.config/vault-template/protected_paths.txt   # one absolute path per line
python3 scripts/build_graph.py && python3 scripts/build_adr_index.py
python3 scripts/state_update.py --test && python3 scripts/test_guards.py && python3 scripts/suggest_notes.py --test
```

The agent is not allowed to edit `.claude/settings.json`, the guard scripts, `.githooks` or the allowlist, you edit those yourself. Open the folder in Obsidian and in Claude Code. Rewrite `CLAUDE.md` to your taste, it is the agent's manual. In Obsidian set the template folder to `Templates` (`{{title}}` and `{{date}}` are filled by the core Templates plugin). Person notes have no fixed folder, put them next to the project or area they belong to. Delete the example notes when you have real ones (`Example Project`, `Example Area`, `Example Resource`, `Example Goal`, `Example Paper`, `Example Concept`, `Fleeting Example`, `Journal/2026-01-01.md`) and remove their lines from the MOCs, `Home.md` and `0-Inbox/_Inbox.md`.

Keep your own vault on a self-hosted or LAN remote. The push gate blocks public hosts on purpose, a private repo on GitHub is blocked too. A host the gate does not recognise as local goes into `.claude-git-remote-allowlist` (one hostname per line, only you edit that file).

## Skills

| Skill | Use |
|---|---|
| `research-capture` | Hand over a paper or claim, get a literature note and later a concept note. |
| `weekly-review` | Runs the weekly rhythm end to end and reports what is wrong. |
| `exam-trainer` | Builds a local exam trainer with graded written answers. |
| `brave-crawl` | Reads one web page with a throwaway headless Brave. |

## Weekly rhythm

Empty the inbox, check each active project has a next action, check each active goal moved, add new knowledge notes to their MOC. Ask the agent for `weekly-review`.

## License

MIT
