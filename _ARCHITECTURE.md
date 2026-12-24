# Architecture

How the pieces fit. Decisions are in `docs/adr/`.

## Components

```mermaid
flowchart LR
    U((You)) --> C[Claude Code]
    C <--> V[(Vault: PARA folders, Knowledge, Goals)]
    C --> SK[Skills: research-capture, weekly-review, exam-trainer, brave-crawl]
    SK --> V
    H[Hooks in .claude/settings.json] --> S[scripts/]
    S -->|writes| G[_GRAPH.md, _STATE.md, docs/adr/README.md]
    G --> C
    C -. git .-> R[(Local remote only)]
```

## Hooks

```mermaid
sequenceDiagram
    participant C as Claude Code
    participant H as Hook script
    participant F as Files
    C->>H: SessionStart
    H->>F: build_graph.py, build_adr_index.py
    C->>H: PreToolUse (Read, Grep, Bash)
    H-->>C: protected-path-guard.py allows or denies
    C->>H: UserPromptSubmit
    H-->>C: suggest_notes.py names matching notes (word search, or hybrid with DIO_HYBRID=1)
    C->>F: Write or Edit a note
    C->>H: PostToolUse
    H->>F: rebuild _GRAPH.md and ADR index
    C->>H: Stop
    H->>F: state_update.py appends one line to _STATE.md
```

## Push gate

```mermaid
flowchart TD
    P[git push] --> D{deny rule in settings.json}
    D -->|agent| X[blocked]
    D -->|you| K[.githooks/pre-push]
    K --> L{remote local or allowlisted?}
    L -->|public host| X
    L -->|yes| OK[push]
```
