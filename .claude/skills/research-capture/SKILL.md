---
name: research-capture
description: Capture a paper, article, study, or claim the user shares into the vault's Knowledge/ pipeline. Triggers on "read this paper", "capture this research", "add this to the vault", "here's a study on...", "distill this", or anything that looks like external research being handed over for filing.
---

# Research capture

Turn a shared source into a literature note, and, only once it can be
restated in the user's own words, a linked concept note. Never skip straight
to a concept note with copy-pasted source text, that defeats the point of the
Zettelkasten layer.

## Steps

1. Check `_GRAPH.md` and `Knowledge/_Knowledge MOC.md` for existing
   notes this source relates to, don't file blind.
2. Create the literature note in `Knowledge/Research/` from
   `Templates/Literature Note.md`. Fill in:
   - `Source`, `Claim / summary` in your own paraphrase, not the abstract
     verbatim.
   - `Key excerpts` only for load-bearing quotes, marked as quotes.
   - `My reaction`: apply the honesty rule from `CLAUDE.md` here. If the
     methodology, sample, or argument is weak, say so specifically, don't
     rubber-stamp it because it's "a study".
3. Decide, out loud to the user, whether this source contains one distillable
   idea or several. One idea per concept note, if there are 2-3 genuinely
   separate ideas, that's 2-3 concept notes, not one overloaded one.
4. For each concept worth keeping: draft the one-sentence claim and the
   explanation in your own words (or the user's, if they state it first),
   using `Templates/Concept Note.md`. Link it back to the literature note via
   `Sources`, and link 2-3 related existing concept notes via
   `Related concepts`.
5. Back-link: add each new concept note to the literature note's
   `Permanent notes spawned` list.
6. Update `Knowledge/_Knowledge MOC.md` with the new notes if they open
   a section that isn't represented there yet.
7. Report back concisely: what got filed, where, and what it links to. Don't
   narrate every intermediate write.