---
paths:
  - "0-Inbox/**"
  - "1-Projects/**"
  - "2-Areas/**"
  - "3-Resources/**"
  - "Goals/**"
  - "Knowledge/**"
  - "Templates/**"
  - "**/_*MOC.md"
---

# Note conventions

- Frontmatter `type` values: `project`, `area`, `resource`, `person`, `literature`, `concept`, `fleeting`, `goal`, `moc`. A new type needs a template and an entry here.
- Internal references are wikilinks (`[[Note Name]]`), not markdown links.
- One idea per concept note. If it says two things, split it.
- Checklists ("Next actions", "Milestones") sit at the top, right after the title.

## Filing check for knowledge notes

A knowledge note is finished only when all four are true, not just intended:
1. Search the vault for the topic first. Extending or linking an existing note beats a near-duplicate.
2. The note itself links 2 or 3 related notes (concept, owning project or area, source).
3. The note is listed in its topical MOC, not only linked from prose elsewhere.
4. `grep` the MOC for the note's name. No hit means step 3 did not happen.

## PARA and inbox

- Projects have an end state, areas do not. A finished or abandoned project moves to `4-Archive`.
- The inbox is transient. Process each item into a note or discard it.
