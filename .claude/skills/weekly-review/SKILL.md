---
name: weekly-review
description: Run the vault's weekly review end to end. Triggers on "weekly review", "let's do the weekly rhythm", "process my week", "vault review", or similar asks to catch the vault up.
---

# Weekly review

Run all four steps in one pass, report a summary at the end. This is a
review, not a silent cleanup, flag what's wrong instead of quietly fixing or
ignoring it.

## Steps

1. **Inbox to zero.** For each note in `0-Inbox`, read it, decide its real
   type (`project`, `area`, `resource`, `person`, `literature`, `concept`,
   `fleeting`, `goal`), move/rewrite it into the right folder using the
   matching `Templates/*.md`, link it to 2-3 existing related notes, then
   remove the inbox stub. If something doesn't clearly belong anywhere yet,
   say so instead of forcing a home for it.
2. **Review `Goals/_Goals MOC.md`.** For each active goal, check whether its
   review log has moved since last time. Apply the honesty rule from
   `CLAUDE.md` directly: name any goal that's stalled, quietly abandoned, or unrealistic
   as stated, and say what a version of it that would actually survive
   contact with reality looks like. Don't default to "still on track" without
   evidence in the review log.
3. **Check `1-Projects`.** Each active project needs at least one open next action, say which ones do not. Look for anything finished or abandoned. Per PARA
   discipline, propose (don't silently execute) moving those into
   `4-Archive`. Only move a project after the user confirms which ones, per
   `CLAUDE.md`'s rule against restructuring without asking.
4. **Check the MOCs.** Every note created or changed this week in `Knowledge`, `1-Projects`, `2-Areas`, `3-Resources` or `Goals` must be listed in its `_*MOC.md`. Add what is missing.
5. **Summarize**: inbox count before/after, notes created, links added,
   goals flagged, archive proposals and their outcome. One tight readout, not
   a blow-by-blow of every file touched.