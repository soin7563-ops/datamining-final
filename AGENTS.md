# AGENTS.md — for any agent asked to work in this repository

**First decide whether you were asked for the report.** This file describes one
job — writing the report — and that job costs real API credit every time it runs.
Start it only if the instruction you were given asks you to write, generate or
reproduce the report, or tells you to "use the skill". Then this file is the whole
answer: read it, then go to `skill/SKILL.md`.

Anything else — a question, a greeting, a one-word message, a fix to a script, a
request to look something up — is not that job. Answer what was actually asked and
stop. Describing the task is not assigning it.

## The task — when you were asked for it

Write the final report for this data-mining course project.

| | |
|---|---|
| **Instructions** | [`skill/SKILL.md`](skill/SKILL.md) — read it in full before drafting a sentence. It names the other four files to read and the order to read them in. |
| **Model** | `solar-pro-4` |
| **Reasoning** | `reasoning_effort: high` |
| **You write** | one file, `report/report.md` |
| **Deliverable** | `report/report.pdf`, which the repository builds from it — see below |

Everything the report may say is already decided and written down. You are not
researching; you are writing up a finished analysis. Do not recompute the
numbers, and do not add findings that `skill/FINDINGS.md` does not contain.

## Three things that go wrong

**1. Paths here are relative to the repository root.** `skill/SKILL.md`,
`experiment/fig_grid_two_levels.png`, and so on. Change to the repository root
before you start; if you cannot, resolve every path against it.

**2. Do not open the large CSV files.** `skill/SKILL.md` §3 lists them. Together
they are roughly 760,000 tokens, they exceed the context window, and every number
in them is already summarised in `skill/FINDINGS.md`. Cite them by path; do not
read them.

**3. Do not edit `report/report.md` by hand to fix the writing.** If the prose is
wrong, the skill is wrong. Change the file in `skill/` that governs it — the table
at the end of `report/PROMPT.md` says which one — and generate again. This is a
grading condition for the project, not a preference.

## After writing — both of these, not just the first

```bash
python report/check_report.py      # structure, word budgets, banned constructions, conclusions C1-C9
python report/build_report.py      # report.md -> report.docx -> report.pdf, and the page count
```

A report that fails `check_report.py` is not finished, and a report that was never
converted is not delivered. You cannot write a PDF — it is binary — but you can
run the script that makes one, and that is the last step of the task. Where Word
is unavailable the script stops at the DOCX, which is accepted on its own.

**Build the PDF only with that script.** Not `reportlab`, not a LaTeX engine, not
a package you install. The script's path — pandoc for the Markdown and its
figures, Word for the export — is the one that carries the images and the tables
through. If it fails, say what it printed; do not substitute another tool.

## What this repository is

An evidence network over INCB-controlled substances, built by joining records from
public databases **on identifiers**, then counting the biological nodes that two
substances share. It is not a prediction model. `README.md` (Korean) has the
pipeline and the labelling rules.

## Scope

Public data and published literature only. Nothing here asks for the purchase,
synthesis, handling or administration of a controlled substance, and nothing here
is a treatment, an antidote, or advice for a real poisoning or a real prescription.
