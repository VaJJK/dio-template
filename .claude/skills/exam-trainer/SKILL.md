---
name: exam-trainer
description: Build a local exam trainer for any course or topic, basics as bullet points plus a browser examiner that grades written answers in percent and repeats weak spots. Triggers on "build me an exam trainer", "exam-trainer", "learning tool for the exam", "quiz me on this in the browser", "I have to learn X for an exam".
---

# Exam trainer

The app is finished and generic (`scripts/server.py`, `assets/index.html`). A new
course means writing one `content.json`. Do not copy or fork the code per course.

## Steps

1. Ask once, if not known: exam date, format, length, and what the user already
   knows the examiner asks.
2. Make a course folder outside the vault (e.g. `~/learning/<course>/examiner/`). Put the
   source texts there (`pdftotext`; image-only slides need a vision pass).
3. Write `content.json`, format as in `assets/content.example.json`:
   - `topics`: the basics first. One topic per thing the user must know cold, 3 to 7
     short `points` each, one `question` per topic. These points are the grading rubric,
     so each one must be checkable against a source. Nothing from memory without
     saying so.
   - `application`: situations ("you are in role X, Y happens"). Never a substitute
     for the basics.
   - `sources`: text files in the folder, used to grade application answers.
   - `image` per topic (optional): file name in `<folder>/images/`. Pictures help recall.
4. `python3 .claude/skills/exam-trainer/scripts/server.py <folder>` (background),
   give the URL.
5. Grade one deliberately weak and one good answer yourself before handing over.
   If code changed: `python3 .claude/skills/exam-trainer/scripts/test_server.py`.
6. "Where am I weak?": read `<folder>/progress.json`.
