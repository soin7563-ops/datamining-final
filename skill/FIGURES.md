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

## Figure 5 — `experiment/fig_three_levels.png` → §5

Three bars: the share of the 4,453 pairs with at least one shared node at the
gene, pathway and outcome level. A white rule inside the pathway and outcome bars
marks the value after the 24 most frequent nodes are removed.

> **Figure 5. Convergence becomes visible one level above the gene.** The same
> 4,453 pairs, counted three times: 3.6% share a gene, 9.3% a KEGG pathway, 13.2% a
> recorded outcome. The white rules give the counts with the 24 most frequent nodes
> removed, and the order is unchanged. The pathway layer is derived from the gene
> layer and is therefore a coarser projection of the same records, not independent
> evidence.

**This figure opens section 5.** It states the section's result in one image.
Place it before the grid, not after.

---

## Figure 6 — `experiment/fig_receptor_split.png` → §5

A diverging bar chart. Receptor and transporter genes recorded for the axis
compounds, opioid counts to the left of a centre line and sedative counts to the
right.

> **Figure 6. The receptors are in the data; they are never shared.** Fifteen
> receptor and transporter genes are recorded for the axis compounds. Six — the
> four opioid receptors among them — appear only for opioids; nine, eight of them
> GABA-A subunits, appear only for sedatives. **None appears for both.** This is
> the structural reason a method that counts shared genes cannot see convergence
> reached through different receptors.

**This figure is the evidence for the central claim.** Until now the claim that
opioids act at OPRM1 and benzodiazepines at GABRA1 was background knowledge
asserted in the text. Here it is a count taken from the collected records. Say so:
the separation is observed, not assumed.

---

## Figure 7 — `experiment/fig_level_inversion.png` → §5

Scatter: gene-level Jaccard on one axis, outcome-level Jaccard on the other. 645
pairs plotted; the 3,808 pairs at the origin are declared, not drawn. Three
reference pairs are ringed.

> **Figure 7. The two levels do not agree, and the controls show why.**
> Diazepam × flunitrazepam share a receptor and sit high on the gene axis.
> Fentanyl × midazolam share an outcome reached through different receptors and sit
> high on the outcome axis. The 3,808 pairs with no shared node at either level are
> omitted rather than crowded onto the origin.

---

## Figure 8 — `experiment/fig_grid_two_levels.png` → §5

Two heat maps, 73 opioids × 61 sedatives, same colour scale, subclass separators,
the selected cell ringed.

> **Figure 8. The same 4,453 pairs, counted at two levels.** Both panels use one
> scale, so the gene panel's emptiness is the finding rather than an artefact of
> scaling. Rows and columns are grouped by subclass; the per-compound subclass is in
> `experiment/grid_axes.csv`.

---

## Figure 9 — `experiment/fig_mechanism_split.png` → §6

The most-shared genes, coloured by mechanism class, each bar directly labelled.

> **Figure 9. Shared genes are metabolic, not neural.** CYP3A4 is shared by 128
> pairs. The only pharmacodynamic gene shared by any pair is KCNH2, a cardiac
> channel, in four. No pair in the grid shares a CNS receptor.

**Placement, and why this figure opens section 6.** Section 5 ends with what the
gene layer cannot see. This figure says what it *can* see, and the answer —
metabolism — is exactly what the selected pair's evidence turns out to consist of.
Open section 6 with it, so the mechanism argument that follows has already been set
up at the scale of the whole grid.

---

## Figure 10 — `experiment/fig_hub_tradeoff.png` → §6

The 24 most frequent disease nodes; those shared by the selected pair in a second
colour.

> **Figure 10. The hub filter removes the outcomes that matter most.** Respiratory
> insufficiency, coma, apnea and hypoxia are all frequent enough to be filtered as
> hubs, and all four are what makes this drug class combination dangerous. Nineteen
> of the 24 are shared by the selected pair. Both filtered and unfiltered counts are
> reported.

**Placement.** Put this immediately after the subsection on what the rule selects,
**before** the CYP3A4 mechanism. It is about which outcome nodes the pair shares,
not about the mechanism, and dropping it into the middle of the enzyme argument
breaks that argument in half.

---

## Figure 11 — `experiment/fig_psychiatric.png` → §7

Psychiatric outcome nodes recorded for each drug class, grouped bars; a marker
flags nodes that also sit in the nervous-system tree.

> **Figure 11. Psychiatric outcomes recorded for both drug classes.** Nodes were
> assigned to MeSH tree F03 using CTD's own disease vocabulary, not by keywords in
> the name. Marked nodes also belong to tree C10, which is why the two trees are
> never summed.

---

## Figure 12 — `experiment/fig_pharmacogenomics.png` → §8

Genes with ClinPGx variant annotations, ranked by how many axis compounds carry
one; genes that are also grid shared nodes in a second colour.

> **Figure 12. The gene with the most pharmacogenomic evidence is one this method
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
| 3 | §5 | The three levels, with and without the hub filter | FINDINGS §5b |
| 4 | §6 | The C1–C4 funnel, and the selected pair's node counts | FINDINGS §6 |
| 5 | §6 | The mechanism records for CYP3A4 and ABCB1, with PMIDs | FINDINGS §6 |
| 6 | §9 | Limits and their magnitudes | FINDINGS §9 |

Table 5 is the condensed form of `experiment/table_final_evidence.csv`, which holds
all 230 rows. Cite the file in the caption so a reader can go to the full version.

A seventh table is welcome if it replaces prose — the strongest candidate is the
three-row comparison in `FINDINGS.md` §6 showing the two higher-scoring pairs that
C4 excluded.
