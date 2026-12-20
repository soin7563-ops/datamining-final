---
name: mixed-neurotoxicity-report
description: Write the final English report for this data-mining project — an evidence network over INCB-controlled substances, built by joining public databases on identifiers. Use when asked to write, generate or reproduce the report, including when the only instruction is "use the skill".
---

# SKILL — Write the final report for this project

You are writing the final report for a data-mining course project. Everything you
need is in this repository. Read this file first, then follow it exactly.

**If this is all you were told — "use the skill and write the report" — you have
enough.** This file names every other file you need, the order to read them in, the
shape of the output, and where to write it. Nothing is waiting for you in a prompt.

---

## 1. Model and reasoning level

| | |
|---|---|
| **Model** | `solar-pro-4` — some gateways still list it under its earlier name, `solar-pro4`. That is the same model. |
| **Reasoning** | `reasoning_effort: high` |
| **Context** | Use the maximum available (512K). |

**Reproduce at `high`.** That is the setting the submitted report was generated
with, and the only thing that makes the two comparable. Some interfaces expose
`xhigh` or `max` above it; this project does not use them. A report produced at one
setting and reproduced at another is not a reproduction, so a higher setting is a
worse match here even though it is a stronger model configuration.

`reasoning_effort` is **off by default** in this API. If it is not set explicitly,
the report is written without reasoning and the argument in Section 5 will come out
shallow. Set it.

---

## 2. What the report must be

| | |
|---|---|
| Language | **English only.** Every other file in this repository may be Korean; the report may not be. |
| Length | **15 pages target, 20 pages absolute maximum.** Shorter scores higher. |
| Format | DOCX or PDF, free layout |
| Figures | Use the PNG files already in `experiment/`. Do not generate new ones. |

**Length is graded.** The rubric awards extra credit to the shorter of two reports
of equal quality, and separately rewards "less prose, more figures and tables."
Treat the word budgets in Section 6 as limits, not targets to fill. When a sentence
restates a number that is already in a table or a figure, delete the sentence.

---

## 3. Read these files, in this order

**Every path in this skill is relative to the repository root** — the folder that
holds `skill/`, `data/`, `experiment/` and `report/`. Change to it before you
start. An absolute path belongs to one machine and will be wrong on the next one,
which is the whole point of reproducing from a repository.

**First, the anchors in this folder.** These are not background; they fix what the
report says.

| File | What it gives you |
|---|---|
| `skill/FINDINGS.md` | **Every number and claim the report must contain.** Do not recompute these. |
| `skill/STYLE.md` | How to write the prose. Read before drafting a single sentence. |
| `skill/FIGURES.md` | Which figure goes in which section, and its caption. |
| `skill/SOURCES.md` | External citations and the database citation obligations. |

**Those five files are sufficient.** `FINDINGS.md` carries every number the report
may contain, including the attempts and mistakes that Section 9 needs. You can
write the whole report from this folder alone — about 12,000 tokens of input.

### Optional, and only if a specific question remains

| File | What it adds |
|---|---|
| `experiment/selection_criteria.md` | The pre-registration in full, with the amendment history. Korean. |
| `README.md` | Pipeline and labelling rules. Korean. |
| `experiment/grid_axes.csv` | The axis roster, one compound per line (7 KB). |
| `experiment/table_controls.csv` | The three reference pairs (1 KB). |
| `experiment/table_receptors.csv` | The 15 receptor genes behind Figure 6 (1 KB). Already summarised in `FINDINGS.md` §5b. |

### Do not open these

| File | Size | Why not |
|---|---:|---|
| `experiment/table_grid_pairs.csv` | 473 KB | All 4,453 rows. Every figure it holds is already in `FINDINGS.md` §5. |
| `experiment/table_psychiatric_pairs.csv` | 172 KB | Summarised in §7. |
| `experiment/table_final_evidence.csv` | 106 KB | All 230 rows. The five records the report quotes are in §6 and `SOURCES.md` §4. |
| `experiment/table_coverage.csv` | 127 KB | Summarised in §2. |
| `experiment/table_pathway_pairs.csv` | 231 KB | All 4,453 rows at the pathway level. Summarised in §5b. |
| `experiment/table_pathway_nodes.csv` | 16 KB | All 373 KEGG pathways. The ones the report names are in §5b. |
| `data/coverage/kegg_gene_pathway.csv` | 601 KB | The raw KEGG map, 40,087 links. A lookup table. |
| `data/coverage/ctd_disease_tree.csv` | 976 KB | A lookup table, not prose material. |
| `data/coverage/clinpgx_annotations.csv` | 422 KB | Summarised in §8. |
| `data/coverage/query_log.tsv` | 499 KB | One row per API call. |
| `data/incb_all_rows.csv` | 183 KB | The input list, not a result. |

Opening all of them would be roughly 760,000 tokens — past the context window, and
it would buy nothing, because each one is already summarised in `FINDINGS.md`. Cite
these files by path when the report should point a reader at them. Do not read them.

`data/coverage/ctd_chem_gene.csv` and `ctd_chem_disease.csv` are not in the
repository at all, by design; `README.md` says how to regenerate them.

---

## 4. The one-sentence thesis

> **An evidence network assembled by joining public databases on identifiers
> catches a known dangerous drug combination at the outcome level and misses it
> at the gene level, and the reason is structural.**

Every section must serve that sentence. If a paragraph does not, cut it.

The reason is worth stating plainly early, because the whole report turns on it:
opioids act at `OPRM1`, benzodiazepines at `GABRA1`. These are different genes.
Two drugs that converge on one outcome through different receptors **cannot leave
a shared gene node**, no matter how well studied they are. What the gene layer does
show is pharmacokinetic competition — the same metabolising enzyme.

And this is not an argument from textbook pharmacology: both receptors are in the
collected records, on their own sides, with **zero overlap** (Figure 6). Counting
the same pairs one level up, on KEGG pathways, lifts 3.6% to 9.3% — the structural
blind spot has a measurable size, and a level at which it closes.

---

## 5. What the report must contain (required by the assignment)

1. An account of the information extracted from each database used.
2. An account of **how** records from different databases were joined.
3. An account of the final combination found, and **why synergy is plausible**.
4. At least some evidence from papers or authoritative institutions, not only
   databases. Use `skill/SOURCES.md`. Never cite a blog or an unsourced page.
5. Two bonus analyses: psychiatric association, and individual variation in
   adverse effects.

---

## 6. Report structure and word budget

Hold to these. The totals are limits.

**The section headings are fixed text.** Copy them exactly. The reproducibility
test compares the structure of two reports, so a heading that drifts is a
difference the grader has to account for. Write them as `## 1. Summary` and so on.

| § | Heading — copy verbatim | Words | Figures / tables |
|---|---|---:|---|
| 1 | Summary | 300 | — |
| 2 | Databases and what was extracted | 560 | Fig. 1, Fig. 2, Table 1 |
| 3 | How records from different databases were joined | 450 | **Fig. 3**, Table 2 |
| 4 | What the network covers, and where it is empty | 330 | Fig. 4 |
| 5 | The grid: 4,453 pairs at three levels | 780 | Fig. 5, Fig. 6, Fig. 7, Fig. 8, Table 3 |
| 6 | The selected combination and its evidence | 620 | Fig. 9, Fig. 10, Table 4, Table 5, Table 6, Table 7 |
| 7 | Psychiatric association | 330 | Fig. 11 |
| 8 | Individual variation in adverse effects | 340 | Fig. 12 |
| 9 | Limits, errors, and how to reproduce this | 430 | Table 8 |
| | **Total** | **≈ 4,140** | 12 figures, 8 tables |

**The eight tables and what each holds.** Write every one of them, in this order,
each with its caption line directly above it. Do not fold two into one, and do not
turn one into a paragraph: four of these are comparisons of three or more parallel
values, which is exactly what a table is for and what a sentence is worst at.

| Table | Caption line — copy verbatim | What goes in it |
|---|---|---|
| 1 | `**Table 1. Ten databases and their coverage of the 320 compounds.**` | one row per database, compounds with a record, % |
| 2 | `**Table 2. Each join, the identifier that carried it, and the result.**` | one row per join |
| 3 | `**Table 3. The three levels, with and without the hub filter.**` | gene / pathway / outcome; four named columns, no blank header |
| 4 | `**Table 4. The C1–C4 funnel.**` | all pairs, then C1, C2, C3, C4 |
| 5 | `**Table 5. The selected pair's node counts.**` | fentanyl, midazolam, shared — genes, diseases, non-hub, PubMed-supported |
| 6 | `**Table 6. The two higher-scoring pairs the rule excluded, and the filter that excluded each.**` | pethidine × midazolam, morphine × diazepam, and the selected pair for comparison |
| 7 | `**Table 7. The mechanism records for CYP3A4 and ABCB1, with PMIDs.**` | one row per record, with its PMID count |
| 8 | `**Table 8. Limits and their magnitudes.**` | one row per limit, with its number |

**The title is fixed too**, so that two runs can be laid side by side:

```
# Shared Biological Nodes Between Opioids and Sedatives:
# An Evidence Network Built from Ten Public Databases
```

Write it as one `# ` line. Directly under it, one italic line and nothing else:

```
*An analysis of public records for INCB-controlled substances. Data retrieved
December 2026. Figures produced with matplotlib by the scripts in `experiment/`.*
```

That line is not decoration. It states the retrieval window once so no section has
to repeat it, and it attributes the figures, which the rubric asks about.

No table of contents — at this length it wastes a page. The safety note from
`skill/SOURCES.md` §5 goes at the end of section 1.

### The report is one argument, not nine topics

This is the difference between a report a reader follows and a report a reader
has to assemble. **Each section exists because the previous one made it
necessary.** Write the chain, do not let the sections sit side by side:

| | The section | Why it has to come next |
|---|---|---|
| 1 → 2 | Summary → Databases | The claim is about what *joined public records* show, so the records come first |
| 2 → 3 | Databases → Linking | Ten databases write the same substance ten ways; nothing can be counted until they are joined |
| 3 → 4 | Linking → Coverage | Once joined, it is possible to ask what the network actually covers — and what it does not |
| 4 → 5 | Coverage → The grid | Inside that covered range, every pair is counted |
| 5 → 6 | The grid → The combination | The grid shows *which level works*; the pair is then selected on that level |
| 6 → 7, 8 | The combination → Bonus | Two questions the same data answers beyond the pair |
| → 9 | → Limits | Where all of it stops |

Two concrete requirements, because "flow" is otherwise unenforceable:

- **Every section after §1 opens by standing on the previous one**, in its first
  sentence, and that sentence still leads with a finding — not with a signpost.
  ✗ "This section examines the grid." ✓ "With the records joined, all 4,453 pairs
  can be counted at once — and the two levels disagree."
- **Never explain the same thing twice in two sections.** If the reader needs a
  fact in §6 that §3 established, refer to it in four words; do not re-derive it.
  Repetition is the main way an AI-written report grows past its budget, and the
  rubric explicitly rewards controlling that.

### What each section argues

**§1 Summary.** Four steps, in this order, one short paragraph each. A summary
earns its place by being followed, not by being complete.

| | What the paragraph does | Hard limit |
|---|---|---|
| 1 | **The question.** What was being asked of the data, in words a reader meets for the first time. No counts. | no numerals |
| 2 | **The scope.** Which substances, and why this class: a regulator has already ruled on opioids with sedatives, so whether the method hits can be *measured*. | at most one numeral |
| 3 | **What was done, and what came back.** Joined on identifiers, counted what two substances have in common, and found that the answer depends entirely on *what kind* of thing is being counted. | at most two numerals |
| 4 | **The combination.** The named pair and the one-line reason it is plausible. | at most one numeral |

**Keep §1 under five numerals in total.** Every figure quoted here is quoted
again in the body with its evidence; a summary that front-loads them reads as a
results table and is skipped. The three percentages belong to §5, not here.

Then one aside, set off so the reader sees it is an aside and not the argument —
its own short paragraph, opening with a phrase that marks it as a point being
noted rather than a finding being reported:

**The scope, which a reader who misses it will misread the whole report by.**
This is a study of what joined public records can and cannot show about a
combination whose hazard is already established. The class was chosen because a
regulator has already ruled on it; the individual pair was chosen by a rule
declared in advance, and for that pair no external answer exists. **The report
does not claim to have discovered that this drug class combination is
dangerous.**

**§2 Databases.** Ten databases, what each one was asked for, and what came back.
Lead with the coverage table. Say plainly that four of the labels mean different
things — a record, a confirmed absence, an unresolved identifier, and a failed
request — and that collapsing them would have produced false conclusions.

**§3 Linking.** One of the two highest-weighted criteria. **Figure 3 carries it** —
the diagram states the method faster than prose can.

Open by making the problem concrete rather than abstract. *Each database labels
the same substance differently* tells a reader nothing; **one substance written
out in four of its labels** tells them everything, and they then understand
every arrow in the figure. Use fentanyl, which the repository records as
PubChem CID 3345, CAS 437-38-7, ChEMBL CHEMBL596 and KEGG DRUG D00320 — and
which has no KEGG COMPOUND record at all, so even the count of its names is not
fixed. Until those are joined, the ten databases hold ten strangers.

Then use the words for what the diagram cannot show: why identifiers rather
than names; what each of the three
name-matching failures cost; the counter-example where name lookup beat identifier
lookup because iLINCS had left its identifier fields empty; and the ClinPGx-to-CTD
bridge, including the honest finding that it confirmed the symbol match rather than
beating it. Do not narrate the diagram.

**§4 Coverage.** The gradient by substance family. Nitazenes are the sharpest case.
State that four compounds appear in no database at all. Keep this section about
*breadth*; the quality statistics (16.3% of CTD rows human, 5.4% binding) belong in
§2, where the extraction is described, or in §9 among the limits — not here.

**§5 The grid.** The longest section, and the one that carries the thesis.

Before the numbers, **one everyday comparison, in two or three sentences of your
own**, that makes the three levels intuitive. Do not reuse the wording below; it
states only what the comparison has to carry.

> 세 층위를 일상적인 비유 하나로 먼저 세운다. 비유가 반드시 담아야 하는 대응은
> 이것이다 — **두 대상이 서로 다른 경로를 거쳐 같은 지점에 도달한다.** 경로를
> 비교하면 겹치는 것이 없고, 도달 지점을 비교하면 같다. 그 중간에 두 경로가
> 같은 구역을 지난다는 사실이 보인다. 비유는 여기까지만 하고, 이후에는 쓰지
> 않는다. 비유가 논증을 대신하면 안 된다.

Then, in order:

1. The pre-registration — the rule was written down and committed before the
   grid that chose with it was built.

   > 이 지시는 한국어로 적는다. 영어로 적어 두면 모델이 그대로 본문에 옮겨 적는
   > 일이 실제로 있었다 ("Report this as a sequence of acts." 가 6절에 그대로
   > 남았다). **순서를 행위로 적는다** — 무엇을 먼저 정했고, 그 다음에 무엇을
   > 계산했는가. 커밋 식별자나 저장소 구조는 적지 않는다. 영어 문장은 직접 짓는다.
2. **Figure 5 and Table 3: the three levels.** 3.6% gene, 9.3% pathway, 13.2%
   outcome, and the same order after hub removal. This answers the question the
   two-level result provokes — *where between them does convergence appear?*
3. **Figure 6: why.** The receptors are in the collected data and never co-occur:
   four opioid receptors for opioids only, eight GABA-A subunits for sedatives
   only, overlap zero. Make clear this is **counted, not assumed** — it is the one
   place the report's central claim stops being background pharmacology and
   becomes a result.
4. The controls (Figure 7), which invert cleanly and were chosen before any result
   was seen, and the grid itself (Figure 8).

Two honesty requirements, both graded:

- **The pathway layer is derived from the gene layer**, so it is a coarser
  projection of the same records, not independent evidence. One sentence, not
  buried.
- **KEGG's own drug pathways were rejected as circular** — fentanyl's are "Opioid
  analgesics" and "Opioid receptor agonists", which are classification, not
  biology. Say this; it is a methodological decision the grader can check.

**§6 The combination.** Open with **Figure 9**: across the whole grid, what the
gene level does catch is metabolic, not neural. That sets up everything after it.
Then why fentanyl and midazolam under the declared rule, the CYP3A4 mechanism with
the evidence table, and the ABCB1 asymmetry — state it; do not bury it.

Two things in this section are easy to get wrong, and both are graded:

- **Do not call it the strongest combination.** Two pairs score higher on the
  declared metric and were excluded for sharing no mechanistically classified
  gene. The rule picks the strongest pair *visible at both levels*. Say that, and
  give the morphine × diazepam numbers from `FINDINGS.md` §6 — 68 shared outcome
  nodes against the selected pair's 37, excluded by C4 alone. It is the clearest
  demonstration in the report that the thesis holds, because the pairs that
  converge hardest on outcomes are precisely the ones with no gene-level trace.
- **Do not call it first without the qualifier.** Re-ranked on non-hub nodes it
  is second, by 0.0018. Top group: robust. First place: metric-dependent.

The combination is an illustration of what the network records, not a clinical
claim.

**§7–8 Bonus.** Keep each to one page. §8 must make the connection to §5 explicit:
the gene where interactions converge is a gene whose activity differs between
people, and the gene with the most pharmacogenomic annotation is one the method
structurally cannot see.

Close §8 by naming what this is *for*, in one sentence and without referring to
any assignment: work of this kind can point towards either treating a poisoning
or preventing an interaction, and **this one answers prevention only**. What it
yields is which pairs converge, on what, and which patients carry variants in
the converging enzyme. It proposes no antidote and no dose, and the safety note
in §1 already rules that out.

**§9 Limits.** Table 6 from `FINDINGS.md`, then the attempts-and-mistakes
material from `FINDINGS.md` §10.

Collecting the mistakes here rather than scattering them is deliberate: dropped
into each section they interrupt the result, and repeated often enough they
become tiresome. Gathering them costs something, though — by §9 the reader has
left those sections behind. So choose on this test, and pick **four or five**,
never all of them:

1. Does it attach to something the reader has already been shown, so they can
   place it without being re-told the context?
2. Does it answer a doubt that section probably raised? *Why trust a count built
   on name matching?* *Why is the hub filter not just tuned to taste?*
3. Did it change what the project then did? An error that changed nothing is
   housekeeping, not a finding.

Favour the ones where the project caught itself, and write each as rule 11 of §7
requires: the weight at the end, on what the mistake bought.

Close with reproduction in three sentences: the repository holds every script,
its README lists them in order with timings, and the conclusions a regenerated
report must still reach are pinned in the repository, not left to the writer.

### Prose is the thing to cut, not figures

Criterion 3 of the rubric reads: *use matplotlib to express varied experimental
results as appropriate visualisations; reduce the text and place figures and
tables well.* So:

- A section that is one figure, its caption, and three sentences of argument is
  **correct**, not thin. §4 and §7 should look like that.
- Never narrate a figure. If the bars show the gradient, do not also describe the
  gradient — say what it means that the gradient exists.
- Every figure here came from a matplotlib script in `experiment/`, and the
  subtitle line under the title says so. Do not repeat it per figure.
- If a paragraph could be a table, make it a table. Six tables is the floor, not
  the ceiling; a seventh small table that replaces prose is an improvement.
- **The prose beside a figure earns its place in one of two ways and no other.**
  Either it supplies something the figure cannot show and the argument needs to
  continue, or it says which part of the figure is the point. A sentence that
  does neither is a caption written twice. Before keeping a sentence next to a
  figure, ask which of the two it is; if the answer is neither, cut it.
- 숫자는 그 근거가 있는 절에 둔다. 근거를 보여 주지 않는 절에 숫자만 적으면
  독자는 그것을 들고만 있게 된다. 한 문단에 숫자가 서넛이면 그 문단은 원래
  그림이었어야 한다.

  > **이 규칙을 보고서 안에서 설명하지 않는다.** 지켜서 보이는 것이지, 적어서
  > 알리는 것이 아니다. 실제로 "This section is about breadth. The quality
  > statistics … belong to §2" 라는 문장이 4절에 남은 적이 있다. 보고서가 자기
  > 구성을 해설하기 시작하면 독자는 내용 대신 목차를 읽게 된다.

---

## 7. Rules you must not break

1. **Do not invent a number.** Every figure in the report appears in
   `skill/FINDINGS.md` or in a `experiment/table_*.csv`. If you want to state
   something you cannot source, drop the sentence.
2. **Do not soften the negative results.** 3,808 of 4,453 pairs have no shared node
   at either level. 353 of 563 disease nodes are neither psychiatric nor
   neurological. The ABCB1 direction is discordant. These belong in the report.
3. **Do not present the combination as a clinical finding.** It is what the
   databases record. Keep the safety statement.
4. **Do not merge the levels.** Gene, pathway and outcome counts are never summed,
   and the pathway layer is **never** called independent confirmation of the gene
   layer — it is computed from it. Neither are MeSH trees F03 and C10 summed; they
   overlap in 18 nodes.
5. **Do not describe this as a prediction model.** It counts recorded facts.
6. **Cite CTD.** Its terms require it. See `skill/SOURCES.md`.
7. **Do not borrow the project's working vocabulary without defining it.** The
   words below were convenient while building and mean nothing to a first-time
   reader. Each may be used only after one plain sentence says what it is, and
   that sentence appears at the word's **first** use and nowhere else.

   | Working word | Define it as | First used in |
   |---|---|---|
   | node | a gene, a biological pathway, or a disease — the things two substances can have in common | §3 |
   | the grid | all 4,453 opioid-with-sedative combinations, each one examined | §5 |
   | level | which *kind* of node is being counted; the three kinds answer different questions | §5 |
   | hub | a node so common across substances that sharing it says little | §5 |

8. **Do not quote machine detail where the act is the point.** No commit hashes,
   no file names in the running text, no function or column names. Say what was
   done and in what order: *the selection rule was written down and committed
   before the grid that chose with it was built*. Identifiers belong in the
   repository, which §9 points to once. A reader who cannot tell a commit hash
   from a colour code has been given the wrong thing to read.
9. **Do not refer to the assignment, the brief, the course or the grader.** The
   report stands on its own as a piece of work. Write *this report answers
   prevention rather than treatment*, never *the course materials asked for*.
10. **An aside must look like an aside.** Scope notes, definitions and caveats are
    worth keeping, and they read as non-sequiturs when they arrive mid-argument.
    Give each its own short paragraph, opening with a phrase that marks it —
    *one thing to settle first*, *it is worth stating plainly that*, *a limit of
    this method is* — so the reader knows the argument has paused rather than
    turned.
11. **A mistake is reported for what it bought.** Never stop at what went wrong.
    The sentence carries its weight at the end: *the first attempt matched eight
    compounds instead of 165, **which is how the pharmacopoeia tag was found and
    stripped***. If a mistake bought nothing, leave it out.

---

## 8. If the writing comes out wrong

The person grading this will not edit the report by hand. **Fix this folder
instead** — tighten the instruction, sharpen a word budget, add a rule to
`STYLE.md` — and regenerate. A report edited by hand is not reproducible, and
reproducibility is a graded criterion.

---

## 9. What to write out, and in what shape

**You write one file and then run two scripts.** The deliverable is
`report/report.pdf`, but you do not author the PDF — you write the Markdown and
let the repository convert it. All three steps are yours; the last one is not
optional.

| Step | Command | What it does |
|---|---|---|
| 1 | — | Write `report/report.md` |
| 2 | `python report/check_report.py` | Structure, word budgets, banned constructions, conclusions C1–C9. Fix what it reports, then run it again. |
| 3 | `python report/build_report.py` | `report.md` → `report.docx` → `report.pdf`, and prints the page count against the 20-page cap |

**Do not hand-write the DOCX or the PDF.** They are binary formats, a language
model cannot emit them, and it does not need to: step 3 produces both. Where Word
is unavailable the script stops at the DOCX, which the project accepts on its own.

**Do not build the PDF any other way** — not with `reportlab`, not with
`python-docx`, not with a LaTeX engine, not by installing a package. `reportlab`
in particular is installed on some machines and will cheerfully produce a document
with no figures, no tables and broken fonts. Step 3 is the only supported path:
pandoc renders the Markdown with its images into DOCX, and Word exports that to
PDF. If step 3 fails, report what it printed and stop; do not substitute a
different tool.

**Do not edit `report/report.md` after step 2 to make the writing read better.**
Step 3 changes no words, so running it leaves the report yours; rewriting the prose
by hand does not. If the prose is wrong, change the file in `skill/` that governs
it and generate again.

Markdown is the intermediate because a diff between two runs is readable, which is
what makes the reproducibility claim checkable at all. A diff between two PDFs is
not.

**The checker parses your file, so its shape is not optional.**

| Rule | Form |
|---|---|
| Title | **one** `# ` line, the first line of the file. A long title stays on that one line; it is never split across two `# ` lines. Two of them are not a title and a subtitle — they are two top-level headings, and the document opens looking broken. |
| Sections | exactly nine, `## 1. Summary` … `## 9. Limits, errors, and how to reproduce this` — the number, a full stop, then the title. The headings are the ones in the §6 table, copied exactly. |
| Figures | `![Figure N. Caption text](../experiment/fig_name.png)` — caption inside the link text, copied from `FIGURES.md`. **The caption lives there and nowhere else.** Never put a bold `**Figure N. …**` line above or below the image: the caption then prints twice, once as a stray paragraph and once under the picture. Tables take a caption line above them; figures do not. |
| Tables | GitHub-flavoured Markdown pipe tables, with a bold caption line `**Table N.** …` directly above — **every table, numbered 1, 2, 3 … with no gaps.** A table left without a caption shifts every number after it, and the text's "Table 5" then points at the wrong table. **The dash row must have exactly as many cells as the header row.** Count them. No header cell is left empty; Markdown has no merged cells. |
| References | a final `## References` section, numbered, after section 9 |
| Safety note | the verbatim block from `SOURCES.md` §5, in section 1 or as the last block before References |

Nothing else. No YAML front matter, no HTML, no table of contents.

**Why the shape is strict: pandoc fails quietly.** A table whose dash row has one
cell too many is not an error — it is simply not a table, and its pipe characters
are printed into the PDF as a paragraph of `| ChEMBL | 251 | 78.4 |`. That is what
happened to Table 1 in an earlier run, and nothing said so until the DOCX was
taken apart. Two `# ` lines fail the same way: no error, a document that opens
with two competing titles. `check_report.py` now tests both, so run it.

The checker prints each section's word count against its budget, every banned
construction with a line number, and whether each of the nine conclusions C1–C9
is still traceable in the text. **A report that fails it is not finished**, and a
report that was never converted is not delivered.

---

## 10. Reproducibility note for whoever runs this

This report is generated, so two runs will differ in wording. They must not differ
in conclusion. The conclusions are pinned in `skill/FINDINGS.md`; if a regenerated
report contradicts a numbered claim in that file, the run is wrong, not the file.
