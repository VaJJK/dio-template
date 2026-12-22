---
paths:
  - "docs/adr/**"
  - "scripts/**"
  - ".claude/**"
---

# ADR rules

Write an ADR, without waiting to be asked, whenever a session makes a real
architectural call in this repo: a new hook, a new external dependency, a
folder-structure decision, a security boundary, a choice between two viable
approaches with real trade-offs. Don't write one for a typo fix or a config
tweak with no real alternative considered. ADRs are immutable once accepted:
a changed decision gets a new numbered file, and the old one's frontmatter
gets `superseded_by` pointing at it, never edited in place, same reasoning as
git history not being a substitute for a readable record of *why*.
