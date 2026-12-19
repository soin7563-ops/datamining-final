# FIGURES — what to place where, and what the caption says

All figures already exist as PNG files in `experiment/`. **Use them as they are.**
Do not regenerate them, do not recolour them, do not crop them.

Captions below are final. Copy them. A caption states what the reader should see,
not what the axes are.

Every figure needs a sentence in the body that refers to it by number before it
appears.

### Write the path with `../`

The headings below give each file as `experiment/fig_name.png`, which is its path
from the repository root. **The report lives in `report/`, so in `report.md` the
link is one level up:**

```markdown
![Figure 1. Ten databases, unequal coverage of the same 320 substances. ChEMBL
holds a record for 251; iLINCS for 22. Four compounds appear in none of the
ten.](../experiment/fig_coverage_by_db.png)
```

The caption goes inside the square brackets, the path inside the parentheses.
`report/check_report.py` resolves these paths and fails on any that do not exist,
so a missing `../` is caught before the document is built.

---

## Figure 1 — `experiment/fig_coverage_by_db.png` → §2

Horizontal bars, ten databases, number of the 320 compounds with a record in each.

> **Figure 1. Ten databases, unequal coverage of the same 320 substances.**
> ChEMBL holds a record for 251; iLINCS for 22. Four compounds appear in none of
> the ten.

---

## Figure 2 — `experiment/fig_coverage_matrix.png` → §2

The coverage matrix: compounds against databases, one cell per query, coloured by
which of the four outcomes the query produced.

> **Figure 2. Every query, and what it returned.** A cell is coloured by outcome:
> a record found, a confirmed absence, an identifier that could not be resolved, or
> a failed request. These are never collapsed into "no data", because three of them
> mean different things.

---

## Figure 3 — `experiment/fig_linking_method.png` → §3

A node-link diagram of the joins. Boxes are databases with the number of compounds
that reached them; each arrow is labelled with the identifier that carried the
join; dashed arrows are the databases that had to be queried by name. Three marked
points show what name matching would have produced.

> **Figure 3. The joins, and the identifier that carried each one.** Every
> database writes the same substance differently, so a join is a decision that two
> records denote the same thing, and an identifier is the evidence for that
> decision. Solid arrows are identifier joins; the dashed arrow marks four
> databases with no usable identifier, queried by name. The three numbered points
> are what name matching alone would have returned.

**This figure carries section 3.** It is the highest-weighted section and the
diagram states the method faster than prose can. Do not restate its contents; use
the words to say why identifiers were chosen and what the three failures taught.

---

## Figure 4 — `experiment/fig_coverage_by_family.png` → §4

Coverage by substance family across databases.

> **Figure 4. Coverage tracks how long a substance has been known.** CTD holds
> records for 97% of benzodiazepines and 27% of nitazenes. Nitazenes are registered
> in KEGG COMPOUND (82%) and almost nowhere else: chemically catalogued,
> biologically undocumented.

---

## Figure 5 — `experiment/fig_level_inversion.png` → §5

Scatter: gene-level Jaccard on one axis, outcome-level Jaccard on the other. 645
pairs plotted; the 3,808 pairs at the origin are declared, not drawn. Three
reference pairs are ringed.

> **Figure 5. The two levels do not agree, and the controls show why.**
> Diazepam × flunitrazepam share a receptor and sit high on the gene axis.
> Fentanyl × midazolam share an outcome reached through different receptors and sit
> high on the outcome axis. The 3,808 pairs with no shared node at either level are
> omitted rather than crowded onto the origin.

---

## Figure 6 — `experiment/fig_grid_two_levels.png` → §5

Two heat maps, 73 opioids × 61 sedatives, same colour scale, subclass separators,
the selected cell ringed.

> **Figure 6. The same 4,453 pairs, counted at two levels.** Both panels use one
> scale, so the gene panel's emptiness is the finding rather than an artefact of
> scaling. Rows and columns are grouped by subclass; the per-compound subclass is in
> `experiment/grid_axes.csv`.

---

## Figure 7 — `experiment/fig_mechanism_split.png` → §5

The most-shared genes, coloured by mechanism class, each bar directly labelled.

> **Figure 7. Shared genes are metabolic, not neural.** CYP3A4 is shared by 128
> pairs. The only pharmacodynamic gene shared by any pair is KCNH2, a cardiac
> channel, in four. No pair in the grid shares a CNS receptor.

---

## Figure 8 — `experiment/fig_hub_tradeoff.png` → §6

The 24 most frequent disease nodes; those shared by the selected pair in a second
colour.

> **Figure 8. The hub filter removes the outcomes that matter most.** Respiratory
> insufficiency, coma, apnea and hypoxia are all frequent enough to be filtered as
> hubs, and all four are what makes this drug class combination dangerous. Nineteen
> of the 24 are shared by the selected pair. Both filtered and unfiltered counts are
> reported.

**Placement.** Put this immediately after the subsection on what the rule selects,
**before** the CYP3A4 mechanism. It is about which outcome nodes the pair shares,
not about the mechanism, and dropping it into the middle of the enzyme argument
breaks that argument in half.

---

## Figure 9 — `experiment/fig_psychiatric.png` → §7

Psychiatric outcome nodes recorded for each drug class, grouped bars; a marker
flags nodes that also sit in the nervous-system tree.

> **Figure 9. Psychiatric outcomes recorded for both drug classes.** Nodes were
> assigned to MeSH tree F03 using CTD's own disease vocabulary, not by keywords in
> the name. Marked nodes also belong to tree C10, which is why the two trees are
> never summed.

---

## Figure 10 — `experiment/fig_pharmacogenomics.png` → §8

Genes with ClinPGx variant annotations, ranked by how many axis compounds carry
one; genes that are also grid shared nodes in a second colour.

> **Figure 10. The gene with the most pharmacogenomic evidence is one this method
> cannot see.** OPRM1 carries variant annotations for eleven axis compounds and
> never appears as a shared node, because only opioids act on it. An independent
> database reproduces the structural limit found in Section 5.

---

## Optional

`experiment/fig_coverage_distribution.png` — how many databases each compound
appears in. Include only if §2 is under its word budget and a page has room.

---

## Tables

Build these from `skill/FINDINGS.md`. Keep them small; a table that runs over a
page break has too many rows.

| # | Section | Content | Source |
|---|---|---|---|
| 1 | §2 | Ten databases and their coverage counts | FINDINGS §2 |
| 2 | §3 | Each join, the identifier used, the result | FINDINGS §3 |
| 3 | §6 | The C1–C4 funnel, and the selected pair's node counts | FINDINGS §6 |
| 4 | §6 | The mechanism records for CYP3A4 and ABCB1, with PMIDs | FINDINGS §6 |
| 5 | §9 | Limits and their magnitudes | FINDINGS §9 |

Table 4 is the condensed form of `experiment/table_final_evidence.csv`, which holds
all 230 rows. Cite the file in the caption so a reader can go to the full version.

A sixth table is welcome if it replaces prose — the strongest candidate is the
three-row comparison in `FINDINGS.md` §6 showing the two higher-scoring pairs that
C4 excluded.
