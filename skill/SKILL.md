# SKILL — Write the final report for this project

You are writing the final report for a data-mining course project. Everything you
need is in this repository. Read this file first, then follow it exactly.

---

## 1. Model and reasoning level

| | |
|---|---|
| **Model** | `solar-pro-4` |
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
| 6 | The selected combination and its evidence | 620 | Fig. 9, Fig. 10, Table 4, Table 5 |
| 7 | Psychiatric association | 330 | Fig. 11 |
| 8 | Individual variation in adverse effects | 340 | Fig. 12 |
| 9 | Limits, errors, and how to reproduce this | 430 | Table 6 |
| | **Total** | **≈ 4,140** | 12 figures, 6 tables |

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

**§1 Summary.** The thesis sentence; the numbers that carry it (**3.6% gene, 9.3%
pathway, 13.2% outcome**, and CYP3A4 shared by 128 pairs against a single
pharmacodynamic gene in 4); the named combination; and one sentence on what the
method cannot do.

State the scope in one sentence, because a reader who misses it will misread the
whole report: **this is a study of what joined public records can and cannot show
about a combination whose hazard is already established.** The opioid–sedative
class is used because a regulator has already ruled on it, which is what makes the
method measurable; the individual pair is selected by the declared rule, for which
no external answer exists. The report does not claim to have discovered that this
drug class combination is dangerous.

**§2 Databases.** Ten databases, what each one was asked for, and what came back.
Lead with the coverage table. Say plainly that four of the labels mean different
things — a record, a confirmed absence, an unresolved identifier, and a failed
request — and that collapsing them would have produced false conclusions.

**§3 Linking.** One of the two highest-weighted criteria. **Figure 3 carries it** —
the diagram states the method faster than prose can, so use the words for what the
diagram cannot show: why identifiers rather than names; what each of the three
name-matching failures cost; the counter-example where name lookup beat identifier
lookup because iLINCS had left its identifier fields empty; and the ClinPGx-to-CTD
bridge, including the honest finding that it confirmed the symbol match rather than
beating it. Do not narrate the diagram.

**§4 Coverage.** The gradient by substance family. Nitazenes are the sharpest case.
State that four compounds appear in no database at all. Keep this section about
*breadth*; the quality statistics (16.3% of CTD rows human, 5.4% binding) belong in
§2, where the extraction is described, or in §9 among the limits — not here.

**§5 The grid.** The longest section, and the one that carries the thesis. Order:

1. The pre-registration — the rule was fixed before the numbers existed, and git
   history shows the order.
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

Close §8 by naming what this is *for*. The course materials ask for hypotheses
about detoxification **or** prevention of adverse interactions; this project
answers the prevention side only, and it should say so in one sentence: the
output is which pairs converge, on what, and which patients carry variants in the
converging enzyme. It proposes no antidote and no dose, and the safety note in §1
already rules that out.

**§9 Limits.** Table 6 from `FINDINGS.md`, then the attempts-and-mistakes material
from `FINDINGS.md` §10 — pick four or five, not all ten, and favour the ones where
the project caught itself. Close with reproduction in three sentences: the
repository holds every script, `README.md` lists them in order with timings, and
`skill/FINDINGS.md` pins the conclusions a regenerated report must still reach.
You do not need to read `README.md` to write that.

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

---

## 8. If the writing comes out wrong

The person grading this will not edit the report by hand. **Fix this folder
instead** — tighten the instruction, sharpen a word budget, add a rule to
`STYLE.md` — and regenerate. A report edited by hand is not reproducible, and
reproducibility is a graded criterion.

---

## 9. What to write out, and in what shape

**Write one file: `report/report.md`.** Do not write the DOCX or the PDF
yourself. The repository converts it and counts the pages:

```bash
python report/check_report.py      # budgets, banned constructions, pinned conclusions
python report/build_report.py      # report.md -> report.docx -> report.pdf (+ page count)
```

Markdown is the source of truth because a diff between two runs is readable, which
is what makes the reproducibility claim checkable at all.

**The checker parses your file, so its shape is not optional.**

| Rule | Form |
|---|---|
| Title | a single `# ` line, first line of the file |
| Sections | exactly nine, `## 1. Summary` … `## 9. Limits, errors, and how to reproduce this` — the number, a full stop, then the title. The headings are the ones in the §6 table, copied exactly. |
| Figures | `![Figure N. Caption text](../experiment/fig_name.png)` — caption inside the link text, copied from `FIGURES.md` |
| Tables | GitHub-flavoured Markdown pipe tables, with a bold caption line `**Table N.** …` directly above |
| References | a final `## References` section, numbered, after section 9 |
| Safety note | the verbatim block from `SOURCES.md` §5, in section 1 or as the last block before References |

Nothing else. No YAML front matter, no HTML, no table of contents.

Run `python report/check_report.py` and fix what it reports **before** returning.
It prints each section's word count against its budget, every banned construction
it found with a line number, and whether each of the nine conclusions C1–C9 is
still traceable in the text. A report that fails the checker is not finished.

---

## 10. Reproducibility note for whoever runs this

This report is generated, so two runs will differ in wording. They must not differ
in conclusion. The conclusions are pinned in `skill/FINDINGS.md`; if a regenerated
report contradicts a numbered claim in that file, the run is wrong, not the file.
