# FINDINGS — the numbers and claims the report must contain

Every value here was computed by the scripts in this repository and checked against
the raw records. **Take them from here. Do not recompute them, and do not round
them differently.**

The grading note says a regenerated report may differ in wording but must not
differ in conclusion. The claims marked **[C1]–[C9]** are those conclusions. If a
generated report contradicts one of them, the run is wrong.

---

## 0. The nine conclusions

- **[C1]** Joining ten public databases on identifiers yields an evidence network
  in which a shared node between an opioid and a sedative appears at the gene level
  in 3.6% of pairs and at the outcome level in 13.2%.
- **[C2]** Almost every shared gene is pharmacokinetic. CYP3A4 is shared by 128
  pairs; the only pharmacodynamic gene shared by any pair is KCNH2, in 4.
- **[C3]** The reason is structural, not a data gap. The receptors are present in
  the data — 6 opioid receptor genes recorded only for opioids, 10 GABA and
  related receptor genes recorded only for sedatives, **and not one recorded for
  both**. Convergence on one outcome through different receptors leaves no shared
  gene node.
- **[C3b]** Counting the same 4,453 pairs on a third, intermediate layer —
  KEGG pathways — gives **3.6% → 9.3% → 13.2%** across gene, pathway and outcome.
  The convergence the gene layer cannot see begins to appear one level up: 257
  pairs share a pathway while sharing no gene, and 90 share
  `hsa04080 Neuroactive ligand-receptor interaction`, the pathway that contains
  both OPRM1 and GABRA1.
- **[C4]** The two pre-registered controls invert on the two levels, confirming
  [C3] from a direction fixed before any result was seen.
- **[C5]** Under the rule fixed before the grid was computed, the selected
  combination is **fentanyl × midazolam**, and its mechanism rests on CYP3A4.
- **[C5b]** The rule selects the strongest pair *visible at both levels*, not the
  strongest pair. The two pairs with higher outcome-level overlap were excluded
  because they share no mechanistically classified gene — which is [C3] holding.
- **[C6]** Counting shared nodes is blind to direction. 37 of 241 shared-gene cases
  are discordant, and the selected pair's second shared gene, ABCB1, is one of them.
- **[C7]** Node count is not evidence volume. 968 of phenobarbital's 1,225 human
  genes come from a single microarray paper.
- **[C8]** The outcome layer is not mainly neurological. 353 of 563 disease nodes
  are neither psychiatric (MeSH F03) nor nervous-system (C10).
- **[C9]** The gene with the most pharmacogenomic annotation, OPRM1, is one this
  method structurally cannot see as a shared node.

---

## 1. Scope

| | |
|---|---:|
| INCB cross-reference table, rows | 373 |
| Unique compounds after normalisation | **320** |
| Non-compound rows (plants/mixtures 4, CPS statistical codes 25, computed codes 4) | 33 |
| INCB Green List (1971 Convention) | 174 |
| INCB Yellow List (1961 Convention) | 145 |
| Listed in both | 1 |
| Mapped into CTD, accepted after back-verification | **223** |
| Excluded (unmatched 74, conflict 13, back-check failed 8, unconfirmed 2) | 97 |

---

## 2. Databases and coverage (Table 1)

Ten databases, 320 compounds, 2,670 logged queries over 105.6 minutes.

| Database | Compounds with a record | % |
|---|---:|---:|
| ChEMBL | 251 | 78.4 |
| PubChem BioAssay | 213 | 66.6 |
| DrugBank | 185 | 57.8 |
| KEGG COMPOUND | 180 | 56.2 |
| KEGG DRUG | 165 | 51.6 |
| CTD (disease) | 127 | 39.7 |
| ClinicalTrials.gov | 115 | 35.9 |
| CTD (gene) | 94 | 29.4 |
| ClinPGx | 88 | 27.5 |
| iLINCS | 22 | 6.9 |

- **4 compounds appear in no database at all.** 140 appear in five or more.
- KEGG COMPOUND and KEGG DRUG are kept apart deliberately: COMPOUND carries
  metabolic-pathway context, DRUG carries target and metabolism annotation. They are
  almost inverse by substance family — nitazenes 82% / 18%, synthetic cannabinoids
  83% / 6%, synthetic cathinones 90% / 10%, barbiturates 50% / 100%,
  benzodiazepines 38% / 85%.

### Four labels, never collapsed

| Label | Meaning |
|---|---|
| integer / ID | queried, record exists |
| `0` | queried, no record |
| `ID?` | identifier not resolved |
| `FAIL` | request failed |

This mattered. Four UniChem failures were retried and **three of the four turned out
to hold real records**; recording them as `0` would have been wrong.

### Coverage is not evenly distributed (Fig. 4)

CTD inclusion by family: benzodiazepines 97%, barbiturates 90%, synthetic cathinones
79%, synthetic cannabinoids 71%, fentanyl analogues 59%, **nitazenes 27%**. Newer
substances are emptier. Nitazenes are registered in KEGG COMPOUND (82%) and almost
nowhere else — chemically catalogued, biologically undocumented.

---

## 3. Linking (Table 2)

| Join | Identifier used | Result |
|---|---|---|
| INCB → PubChem | CAS, then CID | 320 / 320 |
| PubChem → ChEMBL, DrugBank | InChIKey via UniChem | 251 / 185 |
| INCB → CTD chemical | CID → CAS → exact name, then reverse-verified | 223 accepted / 97 rejected |
| CTD → MeSH disease tree | DiseaseID | 5,075 / 5,075, none unresolved |
| CTD ↔ ClinPGx gene | NCBI GeneID published by ClinPGx | 73 / 73 |

### Name matching failed three times, and each failure is instructive

| Failure | What happened | Cost if undetected |
|---|---|---|
| Prefix mismatch | CTD's dictionary writes `MESH:D009020`, its interaction file writes `D009020` | Zero rows kept; the conclusion would have been "controlled substances are absent from CTD" |
| Acronym collision | `PMA` matched Phenylmercuric Acetate, `DET` matched DEET, `DOC` matched Docetaxel, and four more | **17,489 false rows**; an organomercury dataset would have been reported as a designer amphetamine |
| Pharmacopoeia tags | KEGG DRUG writes `Fentanyl (JAN/USP/INN)` | 8 of 320 matched instead of 165 |

Each was caught the same way: a number that contradicted prior knowledge. Rare new
substances cannot have more gene records than morphine.

### Where identifier matching was the weaker choice

iLINCS leaves its `cid` field empty for every one of our compounds and fills
`pubChemID` only partly. Diazepam returns **23 records by name, 0 by `cid`, 11 by
`pubChemID`**. The rule "join on identifiers, not names" holds only when the
database has populated its identifier fields.

### The ClinPGx bridge, stated honestly

ClinPGx gene records publish cross-references, including `NCBI Gene: 1576` and
`Comparative Toxicogenomics Database: 1576` for CYP3A4 — the same value CTD uses.
All 73 genes carry an NCBI Gene id.

**The cross-reference did not beat symbol matching.** There were **0** genes where
the identifiers matched and the symbols did not. Its value is that the join could be
verified, not that it joined more.

It did reveal something else: ClinPGx fills its **CTD-specific** cross-reference for
only 65 of 73 genes, and 4 of the 8 missing ones — ANKS1B, CACNA1E, NECTIN4, NGF —
are present in our CTD data under their NCBI id. The cross-reference named after the
target database was less complete than the shared identifier.

---

## 4. What the CTD extraction contains

| | |
|---|---:|
| Chemical–gene rows scanned | 3,201,495 |
| Kept for our compounds | 35,733 |
| Chemical–disease rows scanned | 9,961,115 |
| Kept | 100,033 (4,971 with direct evidence) |
| False gene rows removed by back-verification | 17,489 |
| **Human rows among the 35,733** | **5,842 (16.3%)** |

Human action types: increases/decreases expression 4,200 (72%), reaction 1,345,
activity 585, **binding 318 (5.4%)**, metabolic processing 162. Most of this network
is expression evidence, not binding evidence, and the report must not describe it as
binding.

Co-treatment records across all 320 compounds, after requiring exactly two bracketed
chemicals: **19 rows, 7 pairs**. Only cocaine × heroin has human records. The
database almost never records combinations, which is why shared-node inference is
needed and why it is hard to validate.

---

## 5. The grid (Fig. 5, Fig. 6, Fig. 7, Fig. 8)

Axes are an explicit roster, one compound per line, in `experiment/grid_axes.csv`,
with five borderline compounds listed as excluded with reasons. **73 opioids × 61
sedatives = 4,453 pairs, all computed, all reported.** Compounds with no evidence are
kept in the axes, because the distribution is itself a result.

| Pairs with at least one shared node | | |
|---|---:|---:|
| Gene level | 160 | 3.6% |
| Outcome (disease) level | 587 | 13.2% |
| Both levels | 102 | 2.3% |
| **Neither** | **3,808** | 85.5% |

### Shared genes, by how many pairs carry them

| Pharmacokinetic | | Other | |
|---|---:|---|---:|
| CYP3A4 | 128 | CXCL8 | 12 |
| CYP3A5 | 8 | CASP3 | 10 |
| CYP2D6 | 6 | MAPK1 | 8 |
| ABCB1 | 6 | MAPK3 | 8 |
| SLC22A2, CES2 | 5 | RELA | 4 |
| UGT1A1 | 4 | | |

**Pharmacodynamic: KCNH2 only, 4 pairs.** KCNH2 is a cardiac channel, not a CNS
target. No pair in the grid shares a receptor. This is [C2] and [C3].

### The pre-registered controls (Fig. 7)

| Pair | Role | Gene Jaccard | Disease Jaccard |
|---|---|---:|---:|
| Diazepam × flunitrazepam | positive control — same target (GABA-A) | **0.2273** | 0.1096 |
| Fentanyl × midazolam | selected pair — different targets, same outcome | 0.1000 | **0.2761** |
| Phenobarbital × THC | bias control — no known relation, both heavily studied | 0.0697 | 0.1122 |

The controls were fixed before any result was seen. They invert: shared targets show
up as shared genes, shared outcomes reached by different targets do not. This is [C4].

### Hub removal, and what it costs (Fig. 10, placed in §6)

The top 24 disease nodes by how many axis compounds carry them include **respiratory
insufficiency (6th, 22 compounds), coma (7th, 21), apnea (15th, 15) and hypoxia
(17th, 14)** — exactly the outcomes that make this combination dangerous. Frequent is
not the same as uninformative. **19 of the 24 hub nodes are shared by the selected
pair.** Both filtered and unfiltered counts are reported.

Sensitivity: removing the top 12 leaves 397 pairs with a shared disease node, the top
24 leaves 307, the top 48 leaves 231.

---

## 5b. The third level: pathways (Fig. 5, Fig. 6, Table 3)

The two-level result raises an obvious question — **if the outcome level sees the
convergence and the gene level does not, where between them does it become
visible?** Pathways are that intermediate level, and the course brief names
`pathway` in both of its data-collection items.

### How the pathway sets were built

Compound → human CTD genes → KEGG human pathways. The whole human gene-to-pathway
map was taken in two KEGG calls: **40,087 links, 9,498 human genes, 373 pathways**
(`data/coverage/kegg_gene_pathway.csv`). Of the **1,379 distinct human genes**
recorded for the axis compounds, **841 (61.0%)** carry at least one KEGG pathway,
giving pathway sets for **46 of the 134** axis compounds.

**Say this in the report, do not bury it.** The pathway layer is *derived from the
gene layer*. It is not an independent observation; it is the same records
re-projected onto a coarser map. That is precisely what makes "different
receptors, same system" expressible — and it also means the pathway layer cannot
confirm the gene layer, because it has no evidence the gene layer does not have.

**Why KEGG's drug pathways were not used.** KEGG also assigns pathways directly to
drugs, but for fentanyl (`D00320`) those are `map07039 Opioid analgesics` and
`map07224 Opioid receptor agonists` — a drug *classification*, not biology.
Counting shared nodes on those would have shown that opioids share an "opioid
analgesics" category with each other. That is circular, and it was rejected. The
route through genes is the non-circular one.

### The three levels, same 4,453 pairs (Table 3)

| Level | Pairs with ≥1 shared node | | With top-24 hubs removed | |
|---|---:|---:|---:|---:|
| Gene | 160 | 3.6% | 160 | 3.6% |
| **Pathway** | **413** | **9.3%** | **220** | **4.9%** |
| Outcome (disease) | 587 | 13.2% | 307 | 6.9% |

The gradient is monotonic **with or without** hub removal, so it is not an artefact
of a few very common nodes. (No hub filter was ever defined at the gene level, so
that row is unchanged by construction — state this rather than leaving the reader
to assume the filter did nothing.)

- **257 pairs share a pathway while sharing no gene.** This is the convergence the
  gene level cannot represent, made countable.
- **90 pairs share `hsa04080 Neuroactive ligand-receptor interaction`**, the
  pathway that contains both OPRM1 and GABRA1; **56 of those 90 share no gene.**
- The selected pair, fentanyl × midazolam, has 178 and 31 pathways, **24 shared**
  (10 after hub removal), and does share `hsa04080`.
- Fifteen nervous-system pathways are recorded for both drug classes, including
  `hsa05032 Morphine addiction` (7 opioids, 6 sedatives), which is **not** a hub.

### The receptors are present, and never shared (Fig. 6)

This is the direct evidence for [C3], which until now the report could only assert
from background pharmacology.

| | Genes | Recorded for opioids | Recorded for sedatives |
|---|---:|---:|---:|
| Opioid receptors (OPRM1, OPRD1, OPRK1, OPRL1) | 4 | 1–7 compounds each | **0** |
| GABA-A subunits (GABRA1, GABRG2, GABRB3, +5) | 8 | **0** | 1–4 compounds each |
| Other (HTR3A, DRD2) | 2 | 1–4 | 0 |
| Other (SLC6A16) | 1 | 0 | 1 |
| **Overlap** | **0** | | |

OPRM1 is recorded for **7 opioids and no sedative**; GABRA1 for **4 sedatives and
no opioid**. The receptors were in the collected data the whole time. They simply
never co-occur, which is why counting shared genes cannot find this combination.
Full table: `experiment/table_receptors.csv`.

### What this adds, and what it does not

It adds an answer to "where does it start to show": one level above the gene. It
does **not** add independent evidence, and it does **not** change the selected
pair — the selection rule C1–C4 was pre-registered on the gene and outcome levels
and was **not** re-run on pathways. The pathway layer was built after the pair was
chosen and is reported as analysis, not as part of the selection.

---

## 6. The selected combination (Table 4, Table 5)

The rule was written down and committed **before** the grid that chose with it
was built, and the order of the commits records that. Report this as a sequence
of acts. **Do not quote the commit identifiers in the report** — a reader cannot
tell one from a colour code, and the claim is about the order of the work, not
about the repository.

| Filter | Pairs remaining |
|---|---:|
| All pairs | 4,453 |
| C1 — both sides have ≥5 human genes and ≥5 disease nodes | 80 |
| C2 — a shared disease node survives hub removal | 67 |
| C3 — at least one shared node has independent PubMed support | 67 |
| C4 — at least one shared gene is classified pharmacokinetic or pharmacodynamic | **50** |

Ranked by disease-level Jaccard, the first is **FENTANYL × MIDAZOLAM** (0.2761).

### What the rule actually selects — say this plainly

Two pairs score **higher** on the declared metric and were excluded. Neither is a
small-denominator artefact; both are well documented on both sides.

| Pair | Disease Jaccard | Shared disease nodes (non-hub) | Shared genes | Excluded by |
|---|---:|---:|---|---|
| Pethidine × midazolam | **0.2885** | 30 (15) | **none** | C1, C4 |
| Morphine × diazepam | **0.2857** | **68 (46)** | CXCL8, FGF2, RELA — all `other` | C4 |
| *Fentanyl × midazolam* | *0.2761* | *37 (18)* | *ABCB1, CYP3A4* | *selected* |

Morphine × diazepam shares 68 outcome nodes, nearly twice the selected pair's 37,
and 46 of them survive hub removal. It fails only because its three shared genes
are inflammatory and signalling genes that the mechanism classifier does not place
in either category.

**This is not a defect in the rule; it is [C3] appearing in the selection itself.**
Opioids act at OPRM1, benzodiazepines at GABRA1, so the pairs that converge most
strongly on shared outcomes are exactly the pairs that leave no mechanistic gene
node. C1–C4 therefore select **the strongest pair visible at both levels**, not the
strongest pair. The report must make that distinction in so many words; writing
"fentanyl × midazolam is the strongest combination" would be false.

### How much of the ranking is hub-driven

Re-ranking the 50 qualifying pairs on non-hub shared nodes alone:

| | Declared metric | Non-hub only |
|---|---|---|
| 1 | Fentanyl × midazolam (0.2761) | Methadone × diazepam (0.1202) |
| 2 | Morphine × midazolam (0.2388) | **Fentanyl × midazolam (0.1184)** |

The selected pair falls to second by 0.0018. Membership of the top group is robust
to the choice of metric; being first is not. Report it that way.

### The grid is complete

Of the 97 compounds excluded at the CTD mapping stage (74 unmatched, 13 conflict,
8 failed back-check, 2 unconfirmed), **none** has a name suggesting an opioid or a
sedative. No axis member was lost to a mapping failure.

*Source for this subsection: `experiment/audit_logic.py`,
`experiment/table_audit_logic.csv`.*

| | Fentanyl | Midazolam | Shared |
|---|---:|---:|---:|
| Human gene nodes | 14 | 8 | 2 |
| Disease nodes (marker/mechanism) | 91 | 80 | 37 |
| Shared disease nodes surviving hub removal | | | 18 |
| …of those, with independent PubMed support | | | 17 |

Shared genes: **CYP3A4** and **ABCB1**.

### Why synergy is plausible — and where the argument stops

**CYP3A4 supports it.** Both compounds are substrates, by direct records:

| Compound | Record | Support |
|---|---|---|
| Fentanyl | "CYP3A4 protein results in increased metabolism of Fentanyl" | PMID 11811955 |
| Midazolam | "CYP3A4 protein results in increased hydroxylation of Midazolam" | 19 PMIDs |
| Midazolam | "CYP3A4 protein results in increased metabolism of Midazolam" | 16 PMIDs |

Two substrates competing for one enzyme is a pharmacokinetic mechanism by which
co-exposure raises concentrations of both beyond what either dose predicts. Midazolam
is the FDA's designated sensitive index substrate for CYP3A, which is independent
confirmation that this enzyme governs its clearance (see `SOURCES.md`).

**ABCB1 does not support it.** The two sides are not symmetric:

| Compound | Record | Role |
|---|---|---|
| Fentanyl | "ABCB1 protein results in increased transport of Fentanyl" (PMID 29669042) | substrate |
| Midazolam | "Midazolam results in increased expression of ABCB1 protein" (PMID 8632764) | inducer |

An inducer raising efflux of a substrate would **lower** exposure. Counted as a
shared node these look like competitors; read as sentences they point in opposite
directions. The report states this. This is [C6].

### Direction across the whole grid

| Shared-gene cases (160 pairs, 241 cases) | |
|---|---:|
| Concordant — both substrates, or both modulators | 138 |
| **Discordant** — one substrate, one modulator | **37** |
| Undetermined — only nested sentences, subject unknown | 66 |

**20 of the 160 pairs** carry at least one discordant shared gene, and the pattern is
systematic rather than scattered: the opioid is the substrate and the sedative the
modulator in almost every case (CYP3A4 in 12 pairs; UGT1A1, CYP2D6 and ABCB1 in 4
each). The known enzyme-inducing behaviour of sedatives appears in the data.

### Evidence quality of the selected pair

| | Fentanyl | Midazolam | Phenobarbital (bias control) |
|---|---:|---:|---:|
| Human genes | 14 | 8 | 1,225 |
| Distinct papers | 11 | 59 | 104 |
| Share of nodes from its single most productive paper | 36% | 25% | **79%** |

The bias control's 183-gene overlap with THC rests on one microarray study,
PMID 19159669. This is [C7]. The selected pair's evidence is distributed.

**Robustness.** Applying a concentration ceiling (which was deliberately *not* added
to the pre-registered rule, because changing a gate after seeing results is what the
pre-registration exists to prevent) leaves the top three pairs unchanged at every
threshold:

| Ceiling | none | <0.90 | <0.80 | <0.70 | <0.50 |
|---|---:|---:|---:|---:|---:|
| Pairs passing C1–C4 | 50 | 45 | 38 | 30 | 18 |
| Rank 1–3 | unchanged at every threshold | | | | |

A 0.70 ceiling eliminates every phenobarbital pair, which is evidence that the
measure detects the bias it was meant to detect.

### The final evidence table (Table 5)

230 rows for this pair — 110 gene, 105 disease, 15 variant — citing **357 distinct
papers**, each row carrying its identifier, species, relation type, raw CTD sentence,
PubMed ids with URLs, source record and retrieval date.
`experiment/table_final_evidence.csv`.

**99 of the 110 gene rows are nested statements** whose grammatical subject is a
third chemical, with our compound as the transported object or the probe substrate.
This is why the raw sentence is kept rather than a summarised action type. Across all
axis compounds the figure is 501 of 2,173 rows (23.1%); it is far higher for this pair
because midazolam is the standard CYP3A probe and so appears in hundreds of
third-party interaction studies.

---

## 7. Psychiatric association (Fig. 11)

Classified by **MeSH tree number** from CTD's own disease vocabulary, not by keywords
in the disease name. F03 is mental disorders, C10 nervous-system diseases. All 5,075
referenced disease nodes resolved in the vocabulary; none was left unclassified.

| Among the 563 disease nodes the axis compounds carry | |
|---|---:|
| F03 — mental disorders | 61 |
| C10 — nervous-system diseases | 167 |
| In both trees | 18 |
| **In neither** | **353** |

The trees overlap, so they are never summed. **353 of 563 — more than half — are
neither.** The outcome layer is largely systemic: cardiovascular, respiratory,
gastrointestinal. This is [C8], and it corrects the project's own framing: "neurotoxicity
evidence network" was narrower than the data.

**29 of the 61 psychiatric nodes are recorded for opioids and sedatives alike**, and
**350 of the 4,453 pairs** share at least one. Most shared: substance withdrawal
syndrome (12 opioids, 21 sedatives), disorders of excessive somnolence (6, 12),
substance-related disorders (12, 6), amnesia (4, 13), cognition disorders (5, 9).

The selected pair shares five: amnesia, cognition disorders, delirium, psychotic
disorders, substance withdrawal syndrome.

---

## 8. Individual variation in adverse effects (Fig. 12)

From ClinPGx clinical annotations, which give variant → gene → drug → evidence level.

| | |
|---|---:|
| Axis compounds with a ClinPGx entry | 65 (28 opioid, 37 sedative) |
| Clinical annotations | 351 |
| Genes | 73 |
| CPIC guideline annotations | 17, across 11 compounds |
| Genes with a CPIC guideline | 6 — CYP2B6, CYP2C19, CYP2C9, CYP2D6, CYP3A5, HLA-B |
| Genes ClinPGx adds that CTD did not give us | 9 — ADRB2, ANKK1, BDNF-AS, CYP2A7P1, HLA-B, HTR3B, MTHFR, SULT1A4, WBP2NL |

**Of the 160 pairs with a shared gene, 11 have variant annotations on that gene for
both compounds.** Fentanyl × midazolam leads again, on CYP3A4: six fentanyl variants
with a best evidence level of **2A** (including rs2242480 and rs2740574) against two
midazolam variants at level 3 (rs12721627, rs35599367). The enzyme the two drugs
compete for is an enzyme whose activity differs between people.

### The gene the method cannot see

Genes with variant annotations, by number of axis compounds: **OPRM1 11**, ABCB1 8,
CYP3A4 7, COMT 7, CYP2D6 7, CYP3A5 6, CYP2C19 6, OPRD1 5, UGT2B7 5.

**OPRM1 ranks first and never appears as a shared node in the grid.** Neither do
OPRD1, OPRK1 or COMT. They are opioid-side genes, so an opioid × sedative pair cannot
share them. An independent database, reached through a different kind of evidence,
reproduces the structural limit found in §5. This is [C9], and the 2021 CPIC guideline
covers exactly these genes — CYP2D6, OPRM1 and COMT — for opioid therapy.

---

## 9. Limits (Table 6)

| Limit | Magnitude |
|---|---|
| Most pairs have no evidence at all | 3,808 of 4,453 |
| Coverage is biased by substance age | nitazenes 27% vs benzodiazepines 97% |
| Human records are a minority of CTD rows | 5,842 of 35,733 (16.3%) |
| Binding evidence is rare | 318 of 5,842 human rows (5.4%) |
| Node count is not evidence volume | phenobarbital: 968 of 1,225 genes from one paper |
| Shared nodes are direction-blind | 37 of 241 cases discordant |
| 23% of gene rows have a third chemical as subject | 501 of 2,173 |
| The hub filter removes the clinically central nodes | respiratory insufficiency, coma, apnea, hypoxia all in the top 24 |
| Combinations are almost never recorded | 19 co-treatment rows across 320 compounds |
| Four databases are queried by name only | ClinicalTrials.gov, KEGG, iLINCS, ClinPGx |
| Four compounds appear in no database | 4 of 320 |
| Axis classification is a human judgement | documented per compound in `grid_axes.csv` |
| Compounds without a CTD mapping are outside the grid | 97 of 320 |

---

## 10. Attempts and mistakes, for section 9

The full record is 51 numbered entries in `experiment/attempt_log.md`. These are the
ones the report uses. **Do not read the log file for this; the table is enough.**
Pick four or five rows, not all of them, and favour the ones where the project
caught itself.

| What went wrong | How it showed | What we did |
|---|---|---|
| CTD's dictionary writes `MESH:D009020`, its interaction file writes `D009020` | Zero rows matched | Strip the prefix; the alternative conclusion would have been "controlled substances are absent from CTD" |
| `PMA`, `DET`, `DOC` and four more acronyms matched unrelated chemicals | 17,489 false gene rows; a rare designer drug outranked morphine | Reverse-verify every mapping against the compound's own identifiers |
| KEGG DRUG writes `Fentanyl (JAN/USP/INN)` | 8 of 320 matched instead of 165 | Strip pharmacopoeia tags before matching |
| Grid axes were derived by regular expressions over compound names | The same method we had just called unreliable; and axes were gated on having evidence, contradicting our own rule | Replaced with a hand-curated roster, one compound per line with reasons, including five disclosed exclusions |
| Psychiatric outcomes were classified by keywords in the disease name | "Substance-induced psychosis" and "psychomotor agitation" were being treated alike | Replaced with MeSH tree numbers from CTD's own vocabulary; all 5,075 nodes resolved |
| The hub filter removes the clinically central outcomes | Respiratory insufficiency, coma, apnea and hypoxia all rank in the top 24 | Not patched. Both filtered and unfiltered counts are reported, with a sensitivity test at 12, 24 and 48 |
| Gate C3 calls an overlap independent when each side cites a different paper, even if one side's evidence is one paper | Phenobarbital: 968 of 1,225 genes from PMID 19159669, yet C3 passes | Deliberately **not** promoted to a new gate, because changing a rule after seeing results is what the pre-registration prevents. Reported as a robustness table instead |
| 23% of CTD gene rows have a third chemical as grammatical subject | `tariquidar inhibits the reaction [ABCB1 ... Fentanyl]` | Keep the raw sentence in the evidence table rather than a summarised action type |
| We nearly claimed the ClinPGx cross-reference let us link what names could not | Audit found 0 genes where identifiers matched and symbols did not | Rewrote the claim: the cross-reference verified the join rather than widening it |
| Counting shared nodes ignores direction | Fentanyl is an ABCB1 substrate; midazolam is an ABCB1 inducer | Added a direction verdict per shared gene; the mechanism argument now rests on CYP3A4 alone |
| The declared rule excludes the purest case of our own thesis | Morphine × diazepam shares 68 outcome nodes against the selected pair's 37, and fails C4 alone | Rule and selected pair left unchanged; recorded as conclusion C5b — C1–C4 select the strongest pair *visible at both levels*, which is the thesis appearing inside the selection step |
| KEGG assigns pathways to drugs directly, and they are a classification | Fentanyl's KEGG pathways are "Opioid analgesics" and "Opioid receptor agonists" — counting those would prove only that opioids are opioids | Routed through genes instead: compound → human CTD gene → KEGG human pathway. The circular route is named in the report as a rejected option |
| Selecting a gene family by name prefix — the same acronym mistake, a second time | Filtering on `HTR` pulled in HTRA1, a serine protease, as a "serotonin receptor" | Prefixes pinned to the numbered symbols (`HTR1`–`HTR7`, `DRD1`–`DRD5`, nine GABA receptor families). The earlier 17,489-row incident is cited in the code comment |
| Two output tables changed between runs with no change to the inputs | The pathway hub cut used `Counter.most_common(24)`, whose tie order follows set iteration and therefore the run's string hash seed; the counts were identical and only the example pathway names moved | Ranking pinned to count descending, then pathway ID. The whole pipeline was then run twice and all 18 output CSVs were byte-identical |

The order of the commits is itself part of the record: the selection rule was
committed before the grid that chose with it.

---

## 11. Things that are true and must not be overstated

- The combination is **what the databases record**, not a clinical finding, and not
  a new discovery — fentanyl × midazolam is a recognised interaction. That is the
  point: the method was tested against a combination whose answer is known.
- The ClinPGx cross-reference **confirmed** the symbol match; it did not beat it.
- The phenobarbital → ABCB1 induction direction is what **CTD records**; the FDA's
  table of substrates, inhibitors and inducers lists carbamazepine, phenytoin and
  rifampin as strong CYP3A inducers and does **not** list phenobarbital, so the
  report must not attribute that classification to the FDA.
- "Independent PubMed support" means the two sides cite different papers. It does
  not mean the two papers are independent experiments.
