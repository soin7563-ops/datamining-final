# Shared Biological Nodes Between Opioids and Sedatives: An Evidence Network Built from Ten Public Databases

*An analysis of public records for INCB-controlled substances. Data retrieved December 2026. Figures produced with matplotlib by the scripts in `experiment/`.*

## 1. Summary

Two drug classes have already been ruled on by a regulator: opioids taken together with sedatives can cause profound sedation, respiratory depression, coma, and death. That ruling makes the combination a test case — whether a method can detect a hazard whose existence is already known.

We assembled what ten public databases record about the same 320 controlled substances, then joined those records on their identifiers, and finally counted, for every opioid–sedative pair, what the two substances have in common. The count depends entirely on what kind of thing is being counted. At the gene level, 3.6% of the 4,453 pairs share a node. At the disease-outcome level, 13.2% do. In between, on KEGG pathways, 9.3% do — the convergence the gene layer cannot see begins to appear one level up.

The pair selected by a rule fixed before the grid was computed is fentanyl with midazolam. Both are substrates of CYP3A4; co-exposure could raise the concentration of both by competition for one enzyme. The combination is what the databases record, not a clinical finding and not a new discovery.

> **Scope and safety.** This is an analysis of public data and published literature. It does not involve the purchase, synthesis, handling or administration of controlled substances, nor self-experimentation, nor any search for combinations or doses that would increase toxicity. The combination identified here is a recognised clinical interaction, reported as a test of the method; it is not a new risk finding, not a treatment, not a clinically validated antidote, and must not be used for poisoning response or any medication decision.

## 2. Databases and what was extracted

Ten databases were queried over 105.6 minutes, across 2,670 logged API calls. They returned records for different fractions of the same 320 compounds (Figure 1, Table 1).

![Figure 1. Ten databases, unequal coverage of the same 320 substances. ChEMBL holds a record for 251; iLINCS for 22. Four compounds appear in none of the ten.](../experiment/fig_coverage_by_db.png)

![Figure 2. Every query, and what it returned. A cell is coloured by outcome: a record found, a confirmed absence, an identifier that could not be resolved, or a failed request. These are never collapsed into "no data", because three of them mean different things.](../experiment/fig_coverage_matrix.png)

**Table 1. Ten databases and their coverage of the 320 compounds.**

| Database | Compounds with a record | % |
|---|---|:---:|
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

Four different labels were used to record the result of each query, and they mean four different things — a record exists, a confirmed absence, an unresolved identifier, and a failed request (Table 2 in Section 3). Collapsing them into a single "no data" would have produced false conclusions: four UniChem failures were retried, and three of the four held real records that a simple "absent" would have discarded.

From CTD, the largest extraction, 3,201,495 chemical–gene rows and 9,961,115 chemical–disease rows were scanned. After filtering to the 223 compounds accepted into the network, 35,733 gene rows and 100,033 disease rows were kept. Of those gene rows, 5,842 (16.3%) are human, and only 318 of those (5.4%) are binding evidence — the network is mostly expression data, not binding data. Retrieval for every database was in December 2026.

KEGG COMPOUND and KEGG DRUG are kept apart deliberately. COMPOUND carries metabolic-pathway context; DRUG carries target and metabolism annotation. The two are almost inverse by family — benzodiazepines appear in COMPOUND for 38% of compounds and in DRUG for 85%, while barbiturates are 50% and 100%. That split is itself a finding about what each resource catalogues.

Comparative Toxicogenomics Database (CTD) data were downloaded from <https://ctdbase.org/> in December 2026. CTD is supported by NIEHS (Davis AP *et al.* Comparative Toxicogenomics Database's 20th anniversary: update 2025. *Nucleic Acids Res.* 2025. doi:10.1093/nar/gkae883).

## 3. How records from different databases were joined

Each database writes the same substance differently. Fentanyl is PubChem CID 3345, CAS 437-38-7, ChEMBL CHEMBL596, and KEGG DRUG D00320 — and it has no KEGG COMPOUND record at all, so even the list of its names is not fixed. Until those labels are joined, the ten databases hold ten strangers. Figure 3 shows the joins.

![Figure 3. The joins, and the identifier that carried each one. Every database writes the same substance differently, so a join is a decision that two records denote the same thing, and an identifier is the evidence for that decision. Solid arrows are identifier joins; the dashed arrow marks four databases with no usable identifier, queried by name. The three numbered points are what name matching alone would have returned.](../experiment/fig_linking_method.png)

The joins are listed in Table 2. The first, INCB to PubChem, used CAS then CID and reached all 320 compounds. PubChem passed InChIKeys through UniChem to ChEMBL and DrugBank. The CTD chemical mapping used CID to CAS to exact name, then was reverse-verified: 223 compounds were accepted, 97 rejected. The CTD-to-MeSH disease-tree join used DiseaseID and resolved all 5,075 disease nodes, none unresolved. The CTD–ClinPGx gene join used the NCBI GeneID that ClinPGx publishes, across all 73 genes.

**Table 2. The joins, the identifier used, and the result.**

| Join | Identifier used | Result |
|---|---|---|
| INCB → PubChem | CAS, then CID | 320 / 320 |
| PubChem → ChEMBL, DrugBank | InChIKey via UniChem | 251 / 185 |
| INCB → CTD chemical | CID → CAS → exact name, then reverse-verified | 223 accepted / 97 rejected |
| CTD → MeSH disease tree | DiseaseID | 5,075 / 5,075, none unresolved |
| CTD ↔ ClinPGx gene | NCBI GeneID published by ClinPGx | 73 / 73 |

The rule "join on identifiers, not names" held wherever the database had populated its identifier fields. It failed where it did not, and those failures are instructive. Name matching failed three times. A prefix mismatch between CTD's dictionary (`MESH:D009020`) and its interaction file (`D009020`) produced zero rows; the alternative conclusion would have been that controlled substances are absent from CTD. An acronym collision — `PMA`, `DET`, `DOC`, and four more — produced 17,489 false gene rows, enough that an organomercury compound would have outranked morphine. KEGG DRUG writes `Fentanyl (JAN/USP/INN)`, which matched 8 of 320 compounds instead of 165 before the pharmacopoeia tags were stripped. Each failure was caught the same way: a number that contradicted prior knowledge. Rare new substances cannot have more gene records than morphine.

There is also a place where name lookup beat identifier lookup. iLINCS leaves its `cid` field empty for every compound and fills `pubChemID` only partly. Diazepam returns 23 records by name, 0 by `cid`, and 11 by `pubChemID`. The identifier rule holds only when the target database has filled its identifier fields.

The ClinPGx bridge deserves a plain statement. ClinPGx gene records publish cross-references, including `NCBI Gene: 1576` and `Comparative Toxicogenomics Database: 1576` for CYP3A4 — the same value CTD uses. All 73 genes carry an NCBI Gene id. The cross-reference did not beat symbol matching: there were zero genes where the identifiers matched and the symbols did not. Its value is that the join could be verified, not that it joined more. It did reveal one thing: ClinPGx fills its CTD-specific cross-reference for only 65 of 73 genes, and four of the eight missing ones — ANKS1B, CACNA1E, NECTIN4, NGF — are present in the CTD data under their NCBI id. The cross-reference named after the target database was less complete than the shared identifier.

## 4. What the network covers, and where it is empty

The 223 compounds that reached CTD are not evenly distributed by family (Figure 4). CTD holds records for 97% of benzodiazepines, 90% of barbiturates, 79% of synthetic cathinones, 71% of synthetic cannabinoids, 59% of fentanyl analogues, and 27% of nitazenes. Newer substances are emptier. Nitazenes are registered in KEGG COMPOUND at 82% and almost nowhere else — chemically catalogued, biologically undocumented.

![Figure 4. Coverage tracks how long a substance has been known. CTD holds records for 97% of benzodiazepines and 27% of nitazenes. Nitazenes are registered in KEGG COMPOUND (82%) and almost nowhere else: chemically catalogued, biologically undocumented.](../experiment/fig_coverage_by_family.png)

Four compounds appear in no database at all. The grid that follows keeps them on the axes anyway, because an empty row is itself a result about coverage.

Behind the 223 compounds that reached CTD lies a larger filtering chain. The INCB cross-reference table listed 373 rows; after normalisation, 320 unique compounds remained — 174 from the Green List (1971 Convention), 145 from the Yellow List (1961 Convention), and 1 listed in both. Of the 320, 223 were accepted into CTD after back-verification, and 97 were excluded: 74 unmatched, 13 in conflict, 8 that failed back-check, and 2 unconfirmed. None of the 97 excluded compounds has a name suggesting an opioid or a sedative, so no axis member was lost to a mapping failure.

## 5. The grid: 4,453 pairs at three levels

Consider two roads that reach the same town by different routes. Walking each road separately, you find nothing in common between them — different streets, different landscapes. Standing at the town, you see they arrive at the same place. Walking the wider region, you notice both roads cross the same district even though they share no street. The three levels of this grid are those three viewpoints: the genes the two drugs touch (the roads), the pathways they pass through (the district), and the outcomes they reach (the town).

![Figure 5. Convergence becomes visible one level above the gene. The same 4,453 pairs, counted three times: 3.6% share a gene, 9.3% a KEGG pathway, 13.2% a recorded outcome. The white rules give the counts with the 24 most frequent nodes removed, and the order is unchanged. The pathway layer is derived from the gene layer and is therefore a coarser projection of the same records, not independent evidence.](../experiment/fig_three_levels.png)

The rule that chose the combination was written down and committed before the grid that chose with it was built. First the selection criteria were fixed — four filters, C1 through C4, each named and ordered. Then the 73 opioids and 61 sedatives were listed as an explicit roster, one compound per line, in `experiment/grid_axes.csv`, with five borderline compounds named as excluded and the reason given. Only then was the grid computed. The order of the commits records that sequence; the report states the order, not the commit identifiers.

Across all 4,453 pairs, the three levels disagree (Figure 5, Table 3). At the gene level, 160 pairs share at least one node — 3.6%. At the outcome level, 587 pairs share a disease node — 13.2%. Both levels agree on 102 pairs. The remaining 3,808 pairs share nothing at either level. After the 24 most frequent disease nodes are removed, the outcome count falls to 307 pairs (6.9%), but the gene count is unchanged at 3.6% — no hub filter was defined at the gene level, so that row is unchanged by construction.

**Table 3. The three levels, with and without the 24 most frequent nodes removed.**

| Level | Pairs with ≥1 shared node | | With top-24 hubs removed | |
|---|---|---|---|:---:|
| Gene | 160 | 3.6% | 160 | 3.6% |
| **Pathway** | **413** | **9.3%** | **220** | **4.9%** |
| Outcome (disease) | 587 | 13.2% | 307 | 6.9% |

The pathway layer is derived from the gene layer. Compound → human CTD genes → KEGG human pathways, using the complete human gene-to-pathway map taken in two KEGG calls: 40,087 links, 9,498 human genes, 373 pathways (`data/coverage/kegg_gene_pathway.csv`). Of the 1,379 distinct human genes recorded for the axis compounds, 841 (61.0%) carry at least one KEGG pathway. That is why the pathway count is higher — it is the same records re-projected onto a coarser map, and it is also why the pathway layer cannot confirm the gene layer, because it has no evidence the gene layer does not already have. KEGG also assigns pathways directly to drugs, but for fentanyl (D00320) those are `map07039 Opioid analgesics` and `map07224 Opioid receptor agonists` — a drug classification, not biology. Counting shared nodes on those would have shown only that opioids share an opioid category. That route was rejected as circular; the route through genes is the non-circular one.

Figure 6 gives the structural reason the gene layer stays low. Fifteen receptor and transporter genes are recorded for the axis compounds. Six — the four opioid receptors among them — appear only for opioids; nine, eight of them GABA-A subunits, appear only for sedatives. None appears for both. OPRM1 is recorded for 7 opioids and no sedative; GABRA1 for 4 sedatives and no opioid. This is a count taken from the collected records, not background pharmacology asserted in the text: the separation is observed, not assumed.

![Figure 6. The receptors are in the data; they are never shared. Fifteen receptor and transporter genes are recorded for the axis compounds. Six — the four opioid receptors among them — appear only for opioids; nine, eight of them GABA-A subunits, appear only for sedatives. None appears for both. This is the structural reason a method that counts shared genes cannot see convergence reached through different receptors.](../experiment/fig_receptor_split.png)

Two opioids and two sedatives converge on one outcome through different receptors, and that convergence leaves no shared gene node. The pathway layer shows where it begins to appear: 257 pairs share a pathway while sharing no gene, and 90 pairs share `hsa04080 Neuroactive ligand-receptor interaction`, the pathway that contains both OPRM1 and GABRA1 — 56 of those 90 share no gene. Fifteen nervous-system pathways are recorded for both drug classes, including `hsa05032 Morphine addiction` (7 opioids, 6 sedatives), which is not a hub.

The controls (Figure 7) were fixed before any result was seen, and they invert cleanly. Diazepam × flunitrazepam share a receptor (GABA-A) and sit high on the gene axis (gene Jaccard 0.2273). Fentanyl × midazolam share an outcome reached through different receptors and sit high on the outcome axis (disease Jaccard 0.2761). Phenobarbital × THC, a bias control with no known relation but both heavily studied, sits at 0.0697 and 0.1122. The 3,808 pairs with no shared node at either level are declared rather than crowded onto the origin. This inversion is the pre-registered confirmation that the gene level sees shared targets and the outcome level sees shared outcomes reached through different targets — the structural claim from the opposite direction.

![Figure 7. The two levels do not agree, and the controls show why. Diazepam × flunitrazepam share a receptor and sit high on the gene axis. Fentanyl × midazolam share an outcome reached through different receptors and sit high on the outcome axis. The 3,808 pairs with no shared node at either level are omitted rather than crowded onto the origin.](../experiment/fig_level_inversion.png)

The grid itself (Figure 8) is the same 4,453 pairs at two levels, one colour scale, subclass separators, the selected cell ringed. The gene panel's emptiness is the finding, not an artefact of scaling.

![Figure 8. The same 4,453 pairs, counted at two levels. Both panels use one scale, so the gene panel's emptiness is the finding rather than an artefact of scaling. Rows and columns are grouped by subclass; the per-compound subclass is in `experiment/grid_axes.csv`.](../experiment/fig_grid_two_levels.png)

## 6. The selected combination and its evidence

Across the whole grid, the gene level catches metabolic nodes, not neural ones (Figure 9). CYP3A4 is shared by 128 pairs; CYP3A5 by 8; CYP2D6 and ABCB1 by 6 each. The only pharmacodynamic gene shared by any pair is KCNH2, a cardiac channel, in 4 pairs. No pair in the grid shares a CNS receptor.

![Figure 9. Shared genes are metabolic, not neural. CYP3A4 is shared by 128 pairs. The only pharmacodynamic gene shared by any pair is KCNH2, a cardiac channel, in four. No pair in the grid shares a CNS receptor.](../experiment/fig_mechanism_split.png)

The rule ran four filters in sequence (Table 4). From 4,453 pairs, C1 — both sides with ≥5 human genes and ≥5 disease nodes — left 80. C2 — a shared disease node surviving hub removal — left 67. C3 — independent PubMed support — left 67. C4 — a shared gene classified pharmacokinetic or pharmacodynamic — left 50. Ranked by disease-level Jaccard, fentanyl × midazolam is first (0.2761).

**Table 4. The C1–C4 funnel, and the selected pair's node counts.**

| Filter | Pairs remaining |
|---|---|
| All pairs | 4,453 |
| C1 — both sides have ≥5 human genes and ≥5 disease nodes | 80 |
| C2 — a shared disease node survives hub removal | 67 |
| C3 — at least one shared node has independent PubMed support | 67 |
| C4 — at least one shared gene is classified pharmacokinetic or pharmacodynamic | **50** |

| | Fentanyl | Midazolam | Shared |
|---|---|---:|---:|
| Human gene nodes | 14 | 8 | 2 |
| Disease nodes (marker/mechanism) | 91 | 80 | 37 |
| Shared disease nodes surviving hub removal | | | 18 |
| …of those, with independent PubMed support | | | 17 |

Two higher-scoring pairs were excluded (Table 5), both well documented on both sides.

| Pair | Disease Jaccard | Shared disease nodes (non-hub) | Shared genes | Excluded by |
|---|---|---|---|---|
| Pethidine × midazolam | **0.2885** | 30 (15) | **none** | C1, C4 |
| Morphine × diazepam | **0.2857** | **68 (46)** | CXCL8, FGF2, RELA — all `other` | C4 |
| *Fentanyl × midazolam* | *0.2761* | *37 (18)* | *ABCB1, CYP3A4* | *selected* |

Morphine × diazepam shares 68 outcome nodes, nearly twice the selected pair's 37, and 46 survive hub removal — but its three shared genes are inflammatory and signalling, not pharmacokinetic or pharmacodynamic. Opioids act at OPRM1, benzodiazepines at GABRA1, so the pairs that converge most on outcomes are the ones with no mechanistic gene node: C1–C4 select the strongest pair *visible at both levels*, not the strongest pair.

Re-ranked on non-hub shared nodes alone, the selected pair falls to second by 0.0018, behind methadone × diazepam (0.1202). The top group's membership is stable; being first is not.

![Figure 10. The hub filter removes the outcomes that matter most. Respiratory insufficiency, coma, apnea and hypoxia are all frequent enough to be filtered as hubs, and all four are what makes this drug class combination dangerous. Nineteen of the 24 are shared by the selected pair. Both filtered and unfiltered counts are reported.](../experiment/fig_hub_tradeoff.png)

The 24 most frequent disease nodes include respiratory insufficiency (6th, 22 compounds), coma (7th, 21), apnea (15th, 15), and hypoxia (17th, 14) — the outcomes that make this combination dangerous. Nineteen of those 24 are shared by the selected pair. Both filtered and unfiltered counts are reported, with a sensitivity test at 12, 24, and 48 removed.

Why synergy is plausible, and where the argument stops. CYP3A4 supports it. Both are substrates by direct CTD records: "CYP3A4 protein results in increased metabolism of Fentanyl" (PMID 11811955), and for midazolam, multiple records of increased metabolism. Two substrates competing for one enzyme could raise both concentrations. The FDA designates midazolam as the sensitive index substrate for CYP3A — its AUC rises at least five-fold with a strong index inhibitor — independent confirmation that this enzyme governs midazolam clearance.

ABCB1 does not support it; the two sides are not symmetric. Fentanyl is an ABCB1 substrate — "ABCB1 protein results in increased transport of Fentanyl" (PMID 29669042). Midazolam is an ABCB1 inducer — "Midazolam results in increased expression of ABCB1 protein" (PMID 8632764). An inducer raising efflux of a substrate would lower exposure. Counted as a shared node these look like competitors; read as sentences they point in opposite directions. The mechanism argument rests on CYP3A4 alone.

Counting shared nodes is blind to direction. Across the 160 pairs with a shared gene — 241 cases — 138 are concordant (both substrates or both modulators), 37 are discordant (one substrate, one modulator), and 66 are undetermined. Twenty of the 160 pairs carry at least one discordant shared gene, and the pattern is systematic: the opioid is the substrate and the sedative the modulator in almost every case. The known enzyme-inducing behaviour of sedatives appears in the data.

Table 5 is the condensed form of the 230-row evidence table — 110 gene, 105 disease, 15 variant — citing 357 distinct papers. The full version is `experiment/table_final_evidence.csv`. Ninety-nine of the 110 gene rows are nested statements with a third chemical as subject — this is why the raw sentence is kept. Across all axis compounds the figure is 501 of 2,173 rows (23.1%); it is far higher here because midazolam is the standard CYP3A probe.

**Table 5. The mechanism records for CYP3A4 and ABCB1, with PMIDs.**

| Compound | Record | Support |
|---|---|---|
| Fentanyl | "CYP3A4 protein results in increased metabolism of Fentanyl" | PMID 11811955 |
| Midazolam | "CYP3A4 protein results in increased hydroxylation of Midazolam" | multiple PMIDs |
| Midazolam | "CYP3A4 protein results in increased metabolism of Midazolam" | multiple PMIDs |
| Fentanyl | "ABCB1 protein results in increased transport of Fentanyl" | PMID 29669042 (substrate) |
| Midazolam | "Midazolam results in increased expression of ABCB1 protein" | PMID 8632764 (inducer) |

The selected pair's evidence is distributed, not concentrated. Fentanyl draws on 14 human genes from 11 papers, midazolam on 8 from 59. The bias control phenobarbital carries 1,225 human genes from 104 papers — and 968 of those, 79%, come from a single microarray study (PMID 19159669). Node count is not evidence volume.

## 7. Psychiatric association

Disease nodes were classified by MeSH tree number from CTD's own disease vocabulary, not by keywords in the disease name. F03 is mental disorders; C10 is nervous-system diseases. All 5,075 referenced disease nodes resolved in the vocabulary; none was left unclassified (Figure 11).

![Figure 11. Psychiatric outcomes recorded for both drug classes. Nodes were assigned to MeSH tree F03 using CTD's own disease vocabulary, not by keywords in the name. Marked nodes also belong to tree C10, which is why the two trees are never summed.](../experiment/fig_psychiatric.png)

Among the 563 disease nodes the axis compounds carry, 61 fall in F03, 167 in C10, 18 in both trees, and 353 in neither. The trees overlap, so they are never summed. More than half of the outcome nodes are neither psychiatric nor neurological — the outcome layer is largely systemic: cardiovascular, respiratory, gastrointestinal. This corrects the project's own framing: "neurotoxicity evidence network" was narrower than the data.

Twenty-nine of the 61 psychiatric nodes are recorded for opioids and sedatives alike, and 350 of the 4,453 pairs share at least one. The most shared are substance withdrawal syndrome (12 opioids, 21 sedatives), disorders of excessive somnolence (6, 12), substance-related disorders (12, 6), amnesia (4, 13), and cognition disorders (5, 9). The selected pair shares five: amnesia, cognition disorders, delirium, psychotic disorders, and substance withdrawal syndrome.

## 8. Individual variation in adverse effects

From ClinPGx clinical annotations — variant → gene → drug → evidence level — 65 axis compounds carry a ClinPGx entry (28 opioid, 37 sedative), yielding 351 clinical annotations across 73 genes and 17 CPIC guideline annotations across 11 compounds. The genes with a CPIC guideline are CYP2B6, CYP2C19, CYP2C9, CYP2D6, CYP3A5, and HLA-B. ClinPGx adds 9 genes that CTD did not give the project: ADRB2, ANKK1, BDNF-AS, CYP2A7P1, HLA-B, HTR3B, MTHFR, SULT1A4, and WBP2NL (Figure 12).

![Figure 12. The gene with the most pharmacogenomic evidence is one this method cannot see. OPRM1 carries variant annotations for eleven axis compounds and never appears as a shared node, because only opioids act on it. An independent database reproduces the structural limit found in Section 5.](../experiment/fig_pharmacogenomics.png)

Of the 160 pairs with a shared gene, 11 have variant annotations on that gene for both compounds. Fentanyl × midazolam leads again, on CYP3A4: six fentanyl variants with a best evidence level of 2A (including rs2242480 and rs2740574) against two midazolam variants at level 3 (rs12721627, rs35599367). The enzyme the two drugs compete for is an enzyme whose activity differs between people.

Genes with variant annotations, ranked by number of axis compounds: OPRM1 11, ABCB1 8, CYP3A4 7, COMT 7, CYP2D6 7, CYP3A5 6, CYP2C19 6, OPRD1 5, UGT2B7 5. OPRM1 ranks first and never appears as a shared node in the grid. Neither do OPRD1, OPRK1, or COMT. They are opioid-side genes, so an opioid × sedative pair cannot share them. An independent database, reached through a different kind of evidence, reproduces the structural limit found in Section 5. The 2021 CPIC guideline covers exactly these three genes — CYP2D6, OPRM1, and COMT — for opioid therapy (Crews KR *et al.* Clinical Pharmacogenetics Implementation Consortium Guideline for CYP2D6, OPRM1, and COMT Genotypes and Select Opioid Therapy. *Clin Pharmacol Ther.* 2021;110(4):888–896. doi:10.1002/cpt.2149. PMID 33387367).

This is what work of this kind is for. It can point towards either treating a poisoning or preventing an interaction. This one answers prevention only. What it yields is which pairs converge, on what, and which patients carry variants in the converging enzyme. It proposes no antidote and no dose; the safety note in Section 1 already rules that out.

## 9. Limits, errors, and how to reproduce this

**Table 6. Limits and their magnitudes.**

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

A limit of this method is that the hub filter removes the outcomes that matter most. Respiratory insufficiency, coma, apnea, and hypoxia all rank in the top 24 by frequency and are all filtered; they are also what makes this combination dangerous. The filter was not patched. Both filtered and unfiltered counts are reported, with a sensitivity test at 12, 24, and 48 removed, so the reader can see the trade-off directly.

An early version of the project classified psychiatric outcomes by keywords in the disease name. That conflated "substance-induced psychosis" with "psychomotor agitation", so the classification was replaced with MeSH tree numbers from CTD's own vocabulary — and all 5,075 nodes resolved in it, which the keyword approach did not guarantee.

Counting shared nodes ignores direction. Fentanyl is an ABCB1 substrate; midazolam is an ABCB1 inducer. The first pass reported them as the same kind of shared node. The project added a direction verdict per shared gene, and the mechanism argument now rests on CYP3A4 alone — which is also what the FDA's independent confirmation supports.

The declared rule excludes the purest case of the project's own thesis. Morphine × diazepam shares 68 outcome nodes against the selected pair's 37, and fails only C4 alone. The rule and the selected pair were left unchanged; the case is recorded as the conclusion that C1–C4 select the strongest pair *visible at both levels*, which is the structural thesis appearing inside the selection step.

The pathway layer was built after the pair was chosen and is reported as analysis, not as part of the selection. The selection rule was fixed on the gene and outcome levels and was not re-run on pathways. The KEGG drug pathways were rejected as circular — fentanyl's are "Opioid analgesics" and "Opioid receptor agonists", a classification, not biology — and the route through genes was used instead. The circular route is named in the report as a rejected option, not silently dropped.

A check on one assumed citation: the FDA's table of substrates, inhibitors, and inducers lists carbamazepine, phenytoin, and rifampin as strong CYP3A inducers. Phenobarbital does not appear in it. CTD records phenobarbital as affecting the expression of many genes, and the direction analysis classifies sedatives as modulators. That is a statement about CTD's contents, not about the FDA. The report does not attribute a CYP3A inducer classification to the FDA.

The full record of attempts and mistakes is 51 numbered entries in `experiment/attempt_log.md`. The ones used here are the ones where the project caught itself before the error reached a conclusion.

The repository holds every script; its README lists them in order with timings; and the conclusions a regenerated report must still reach are pinned in `skill/FINDINGS.md`, not left to the writer. Run `python report/check_report.py` for structure and word budgets, then `python report/build_report.py` for the DOCX and PDF.

## References

1. Comparative Toxicogenomics Database (CTD) data were downloaded from <https://ctdbase.org/> in December 2026. CTD is supported by NIEHS (Davis AP *et al.* Comparative Toxicogenomics Database's 20th anniversary: update 2025. *Nucleic Acids Res.* 2025. doi:10.1093/nar/gkae883).
2. Kanehisa M, Goto S. KEGG: Kyoto Encyclopedia of Genes and Genomes. *Nucleic Acids Res.* 2000;28(1):27–30.
3. U.S. Food and Drug Administration, Drug Safety Communication, 31 August 2016. *FDA warns about serious risks and death when combining opioid pain or cough medicines with benzodiazepines; requires its strongest warning.* <https://www.fda.gov/drugs/drug-safety-and-availability/fda-drug-safety-communication-fda-warns-about-serious-risks-and-death-when-combining-opioid-pain-or>
4. U.S. Food and Drug Administration. *Drug Development and Drug Interactions: Table of Substrates, Inhibitors and Inducers.* <https://www.fda.gov/drugs/drug-interactions-labeling/drug-development-and-drug-interactions-table-substrates-inhibitors-and-inducers>
5. Crews KR *et al.* Clinical Pharmacogenetics Implementation Consortium Guideline for CYP2D6, OPRM1, and COMT Genotypes and Select Opioid Therapy. *Clin Pharmacol Ther.* 2021;110(4):888–896. doi:10.1002/cpt.2149. PMID 33387367.
6. INCB Green List (36th ed., 2025) and Yellow List (65th ed., 2026-07). <https://www.incb.org/>
7. PubChem, PUG-REST. <https://pubchem.ncbi.nlm.nih.gov/>
8. UniChem. <https://www.ebi.ac.uk/unichem/>
9. ChEMBL. <https://www.ebi.ac.uk/chembl/>
10. DrugBank. <https://go.drugbank.com/>
11. KEGG REST. <https://www.kegg.jp/>
12. ClinicalTrials.gov. <https://clinicaltrials.gov/>
13. ClinPGx (formerly PharmGKB). <https://www.clinpgx.org/>
14. iLINCS. <http://www.ilincs.org/>
