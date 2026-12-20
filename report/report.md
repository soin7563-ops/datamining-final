# Shared Biological Nodes Between Opioids and Sedatives:
# An Evidence Network Built from Ten Public Databases

*An analysis of public records for INCB-controlled substances. Data retrieved December 2026. Figures produced with matplotlib by the scripts in `experiment/`.*

## 1. Summary

The question was whether an evidence network built by joining public databases on identifiers could detect a known dangerous drug combination at the level of shared biological nodes. The combination was chosen because a regulator had already ruled on it, so whether the method succeeded could be measured rather than asserted.

We took the 320 substances listed in the INCB Green and Yellow Lists and queried ten public databases for each one. Records from different databases were joined on identifiers — CAS numbers, PubChem CIDs, InChIKeys, NCBI GeneIDs — wherever a database provided them. Where identifiers were absent, names were used as a fallback and the failures were documented. The joined records were then counted: for each of 4,453 opioid-with-sedative pairs, we counted the genes, pathways and disease nodes that the two substances had in common.

The answer depended on what kind of node was being counted. At the gene level, 160 pairs shared at least one gene; at the disease level, 587 pairs did. The gap is structural: the opioid receptor OPRM1 is recorded only for opioids, the GABA-A subunit GABRA1 only for sedatives, and the two never co-occur, so two drugs that converge on one outcome through different receptors leave no shared gene node.

Under a rule written down and committed before the grid was computed, the selected combination is fentanyl × midazolam. Both are CYP3A4 substrates; two substrates competing for one enzyme is a pharmacokinetic mechanism by which co-exposure could raise both concentrations. This is what the databases record, not a new clinical finding.

**Scope and safety.** This is an analysis of public data and published literature. It does not involve the purchase, synthesis, handling or administration of controlled substances, nor self-experimentation, nor any search for combinations or doses that would increase toxicity. The combination identified here is a recognised clinical interaction, reported as a test of the method; it is not a new risk finding, not a treatment, not a clinically validated antidote, and must not be used for poisoning response or any medication decision.

## 2. Databases and what was extracted

CTD is supported by NIEHS (Davis AP *et al.* Comparative Toxicogenomics Database's 20th anniversary: update 2025. *Nucleic Acids Res.* 2025. doi:10.1093/nar/gkae883).

Figure 1 shows the coverage. ChEMBL holds a record for 251 of the 320 substances; iLINCS for 22. Four compounds appear in no database at all.

![Figure 1. Ten databases, unequal coverage of the same 320 substances. ChEMBL holds a record for 251; iLINCS for 22. Four compounds appear in none of the ten.](../experiment/fig_coverage_by_db.png)

Figure 2 shows every query and which of four outcomes it produced. The four outcomes are not interchangeable: an integer means a record was found, `0` means a record was confirmed absent, `ID?` means an identifier could not be resolved, and `FAIL` means the request failed. Four UniChem failures were retried and three held real records, so collapsing them into "no data" would have been wrong. The labels are kept distinct throughout.

![Figure 2. Every query, and what it returned. A cell is coloured by outcome: a record found, a confirmed absence, an identifier that could not be resolved, or a failed request. These are never collapsed into "no data", because three of them mean different things.](../experiment/fig_coverage_matrix.png)

**Table 1. Ten databases and their coverage of the 320 INCB-listed substances, queried December 2026.**

| Database | Compounds with a record | % |
|---|---|---:|---:|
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

Coverage is not even. KEGG COMPOUND and KEGG DRUG are kept apart deliberately: COMPOUND carries metabolic-pathway context, DRUG carries target and metabolism annotation. The two are almost inverse by substance family — nitazenes 82% / 18%, synthetic cannabinoids 83% / 6%, synthetic cathinones 90% / 10%, barbiturates 50% / 100%, benzodiazepines 38% / 85%. Of the 35,733 chemical–gene rows kept for our compounds, 5,842 (16.3%) are human; binding evidence accounts for 318 of those (5.4%). Most of this network is expression evidence, not binding evidence.

## 3. How records from different databases were joined

Figure 3 carries this section. Each box is a database with the number of compounds that reached it; each solid arrow is a join carried by an identifier; the dashed arrows mark four databases with no usable identifier, queried by name. The three numbered points are what name matching alone would have returned.

![Figure 3. The joins, and the identifier that carried each one. Every database writes the same substance differently, so a join is a decision that two records denote the same thing, and an identifier is the evidence for that decision. Solid arrows are identifier joins; the dashed arrow marks four databases with no usable identifier, queried by name. The three numbered points are what name matching alone would have returned.](../experiment/fig_linking_method.png)

A single substance illustrates why identifiers matter. Fentanyl is recorded as PubChem CID 3345, CAS 437-38-7, ChEMBL CHEMBL596, and KEGG DRUG D00320. It has no KEGG COMPOUND record at all, so even the count of its names is not fixed. Until those identifiers are joined, the ten databases hold ten strangers.

The joins, summarised in Table 2, are: INCB → PubChem on CAS then CID (320 / 320); PubChem → ChEMBL and DrugBank via InChIKey through UniChem (251 / 185); INCB → CTD chemical on CID → CAS → exact name, then reverse-verified (223 accepted, 97 rejected); CTD → MeSH disease tree on DiseaseID (5,075 / 5,075, none unresolved); and CTD ↔ ClinPGx gene on NCBI GeneID (73 / 73).

**Table 2. Each join, the identifier that carried it, and the result.**

| Join | Identifier used | Result |
|---|---|---|
| INCB → PubChem | CAS, then CID | 320 / 320 |
| PubChem → ChEMBL, DrugBank | InChIKey via UniChem | 251 / 185 |
| INCB → CTD chemical | CID → CAS → exact name, then reverse-verified | 223 accepted / 97 rejected |
| CTD → MeSH disease tree | DiseaseID | 5,075 / 5,075, none unresolved |
| CTD ↔ ClinPGx gene | NCBI GeneID published by ClinPGx | 73 / 73 |

Name matching failed three times, and each failure is instructive. A prefix mismatch — CTD's dictionary writes `MESH:D009020`, its interaction file writes `D009020` — produced zero rows kept; the alternative conclusion would have been that controlled substances are absent from CTD. Acronym collision — `PMA` matched Phenylmercuric Acetate, `DET` matched DEET, `DOC` matched Docetaxel — produced 17,489 false gene rows; an organomercury dataset would have been reported as a designer amphetamine. KEGG DRUG writes `Fentanyl (JAN/USP/INN)`, which matched 8 of 320 compounds instead of 165. Each was caught the same way: a number that contradicted prior knowledge.

Identifier matching was the weaker choice for iLINCS, which leaves its `cid` field empty for every compound and fills `pubChemID` only partly. Diazepam returns 23 records by name, 0 by `cid`, 11 by `pubChemID`. The rule "join on identifiers, not names" holds only when the database has populated its identifier fields.

The ClinPGx bridge: ClinPGx gene records publish cross-references including `NCBI Gene: 1576` and `Comparative Toxicogenomics Database: 1576` for CYP3A4 — the same value CTD uses. All 73 genes carry an NCBI Gene id. The cross-reference did not beat symbol matching: there were 0 genes where the identifiers matched and the symbols did not. Its value is that the join could be verified, not that it joined more.

## 4. What the network covers, and where it is empty

Figure 4 shows the gradient by substance family. Coverage tracks how long a substance has been known. CTD holds records for 97% of benzodiazepines and 27% of nitazenes. The newer the substance, the emptier the databases.

![Figure 4. Coverage tracks how long a substance has been known. CTD holds records for 97% of benzodiazepines and 27% of nitazenes. Nitazenes are registered in KEGG COMPOUND (82%) and almost nowhere else: chemically catalogued, biologically undocumented.](../experiment/fig_coverage_by_family.png)

The gradient is not uniform across databases. Benzodiazepines reach 97% in CTD, barbiturates 90%, synthetic cathinones 79%, synthetic cannabinoids 71%, fentanyl analogues 59%, and nitazenes 27%. Nitazenes are the sharpest case: they are registered in KEGG COMPOUND (82%) and almost nowhere else. They are chemically catalogued — present in the metabolite and pathway tables — but biologically undocumented: no gene interactions, no disease associations, no clinical trials. A substance can be known to a chemist and unknown to a biologist.

The coverage matrix in Figure 2 makes the same point at higher resolution. Each cell is one query, one substance, one database, coloured by which of the four outcomes it produced. The pattern across the 320 rows is that the well-established substances cluster toward the record end and the recent ones toward the empty end, but the detail matters. A substance absent from CTD may still appear in ChEMBL or DrugBank; a substance absent from all gene databases may still have a KEGG DRUG record with target annotation. The emptiness is per-database, not per-substance.

Four compounds appear in no database at all. 140 appear in five or more. The four with no record are not errors in the query pipeline: each was queried against all ten databases, and each returned only confirmed-absence or failed-request labels. They are substances so recent or so obscure that no public database has indexed them. Their presence in the axes is intentional — the grid reports them as empty, because a count that silently dropped them would overstate coverage.

This section is about breadth. The quality statistics — 16.3% of CTD rows human, 5.4% binding — belong to §2, where the extraction is described. The question here is not how good the records are but where they exist.

## 5. The grid: 4,453 pairs at three levels

Think of two drugs travelling to the same destination by different roads. At road level you see no overlap — the roads do not meet. At destination level you see they arrived at the same place. At the intermediate level — the districts the roads pass through — you see that both roads cross the same area even though they never touch. The gene level is the road; the pathway level is the district; the outcome level is the destination.

Figure 5 states the result in one image. The same 4,453 opioid-with-sedative pairs, counted three times: 3.6% share a gene, 9.3% a KEGG pathway, 13.2% a recorded outcome.

![Figure 5. Convergence becomes visible one level above the gene. The same 4,453 pairs, counted three times: 3.6% share a gene, 9.3% a KEGG pathway, 13.2% a recorded outcome. The white rules give the counts with the 24 most frequent nodes removed, and the order is unchanged. The pathway layer is derived from the gene layer and is therefore a coarser projection of the same records, not independent evidence.](../experiment/fig_three_levels.png)

The rule was written down and committed before the grid that chose with it was built. The axes are an explicit roster, one compound per line, in `experiment/grid_axes.csv`: 73 opioids × 61 sedatives = 4,453 pairs, all computed, all reported. Compounds with no evidence are kept in the axes, because the distribution is itself a result.

**Table 3. The three levels, with and without the 24 most frequent nodes removed.**

| Level | Pairs with ≥1 shared node | | With top-24 hubs removed | |
|---|---:|---:|---:|---:|
| Gene | 160 | 3.6% | 160 | 3.6% |
| Pathway | 413 | 9.3% | 220 | 4.9% |
| Outcome (disease) | 587 | 13.2% | 307 | 6.9% |

The gradient is monotonic with or without hub removal, so it is not an artefact of a few very common nodes. At the gene level, 160 pairs (3.6%) share at least one gene; at the outcome level, 587 (13.2%) do; both levels, 102 (2.3%); neither, 3,808 (85.5%).

Figure 6 is the evidence for why. The receptors are present in the collected data and never shared: four opioid receptors (OPRM1, OPRD1, OPRK1, OPRL1) are recorded for 1–7 opioids each and for zero sedatives; eight GABA-A subunits (GABRA1, GABRG2, GABRB3, and five more) are recorded for 1–4 sedatives each and for zero opioids. None appears for both. OPRM1 is recorded for 7 opioids and no sedative; GABRA1 for 4 sedatives and no opioid. This separation is observed in the data, not assumed from background pharmacology — it is the structural reason a method that counts shared genes cannot see convergence reached through different receptors.

![Figure 6. The receptors are in the data; they are never shared. Fifteen receptor and transporter genes are recorded for the axis compounds. Six — the four opioid receptors among them — appear only for opioids; nine, eight of them GABA-A subunits, appear only for sedatives. None appears for both. This is the structural reason a method that counts shared genes cannot see convergence reached through different receptors.](../experiment/fig_receptor_split.png)

The pathway layer is derived from the gene layer. Compound → human CTD genes → KEGG human pathways. The whole human gene-to-pathway map was taken in two KEGG calls: 40,087 links, 9,498 human genes, 373 pathways. Of the 1,379 distinct human genes recorded for the axis compounds, 841 (61.0%) carry at least one KEGG pathway, giving pathway sets for 46 of the 134 axis compounds. The pathway layer is a coarser projection of the same records, not independent evidence — which is precisely what makes "different receptors, same system" expressible.

KEGG's own drug pathways were rejected as circular. For fentanyl (D00320), KEGG assigns `map07039 Opioid analgesics` and `map07224 Opioid receptor agonists` — a drug classification, not biology. Counting those would have shown only that opioids are opioids.

257 pairs share a pathway while sharing no gene. 90 share `hsa04080 Neuroactive ligand-receptor interaction`, the pathway that contains both OPRM1 and GABRA1; 56 of those 90 share no gene. The selected pair, fentanyl × midazolam, has 178 and 31 pathways, 24 shared (10 after hub removal), and does share `hsa04080`. Fifteen nervous-system pathways are recorded for both drug classes, including `hsa05032 Morphine addiction` (7 opioids, 6 sedatives), which is not a hub.

Figure 7 shows the two levels do not agree, and the controls show why. Diazepam × flunitrazepam share a receptor and sit high on the gene axis. Fentanyl × midazolam share an outcome reached through different receptors and sit high on the outcome axis. The 3,808 pairs with no shared node at either level are declared, not drawn.

![Figure 7. The two levels do not agree, and the controls show why. Diazepam × flunitrazepam share a receptor and sit high on the gene axis. Fentanyl × midazolam share an outcome reached through different receptors and sit high on the outcome axis. The 3,808 pairs with no shared node at either level are omitted rather than crowded onto the origin.](../experiment/fig_level_inversion.png)

The controls were fixed before any result was seen. Diazepam × flunitrazepam is the positive control — same target (GABA-A) — with gene Jaccard 0.2273 and disease Jaccard 0.1096. Phenobarbital × THC is the bias control — no known relation, both heavily studied — with gene Jaccard 0.0697 and disease Jaccard 0.1122. They invert: shared targets show up as shared genes; shared outcomes reached by different targets do not.

Figure 8 shows the grid itself: two heat maps, 73 opioids × 61 sedatives, same colour scale, subclass separators, the selected cell ringed.

![Figure 8. The same 4,453 pairs, counted at two levels. Both panels use one scale, so the gene panel's emptiness is the finding rather than an artefact of scaling. Rows and columns are grouped by subclass; the per-compound subclass is in `experiment/grid_axes.csv`.](../experiment/fig_grid_two_levels.png)

## 6. The selected combination and its evidence

Figure 9 opens this section. Across the whole grid, the gene level does catch something — but it is metabolic, not neural. CYP3A4 is shared by 128 pairs. The only pharmacodynamic gene shared by any pair is KCNH2, a cardiac channel, in four. No pair in the grid shares a CNS receptor. This is what the gene layer sees; the mechanism argument that follows rests on exactly this.

![Figure 9. Shared genes are metabolic, not neural. CYP3A4 is shared by 128 pairs. The only pharmacodynamic gene shared by any pair is KCNH2, a cardiac channel, in four. No pair in the grid shares a CNS receptor.](../experiment/fig_mechanism_split.png)

The rule was written down and committed before the grid that chose with it was built, and the order of the commits records that. Report this as a sequence of acts. The funnel: all 4,453 pairs; C1 — both sides have ≥5 human genes and ≥5 disease nodes — leaves 80; C2 — a shared disease node survives hub removal — leaves 67; C3 — at least one shared node has independent PubMed support — leaves 67; C4 — at least one shared gene is classified pharmacokinetic or pharmacodynamic — leaves 50. Ranked by disease-level Jaccard, the first is fentanyl × midazolam (0.2761).

**Table 4. The C1–C4 funnel, and the selected pair's node counts.**

| Filter | Pairs remaining |
|---|---|
| All pairs | 4,453 |
| C1 — both sides have ≥5 human genes and ≥5 disease nodes | 80 |
| C2 — a shared disease node survives hub removal | 67 |
| C3 — at least one shared node has independent PubMed support | 67 |
| C4 — at least one shared gene is classified pharmacokinetic or pharmacodynamic | 50 |

| | Fentanyl | Midazolam | Shared |
|---|---|---:|---:|---:|
| Human gene nodes | 14 | 8 | 2 |
| Disease nodes (marker/mechanism) | 91 | 80 | 37 |
| Shared disease nodes surviving hub removal | | | 18 |
| …of those, with independent PubMed support | | | 17 |

The rule selects the strongest pair visible at both levels, not the strongest pair. Two pairs score higher on the declared metric and were excluded, and neither is a small-denominator artefact.

| Pair | Disease Jaccard | Shared disease nodes (non-hub) | Shared genes | Excluded by |
|---|---|---:|---:|---|---|
| Pethidine × midazolam | 0.2885 | 30 (15) | none | C1, C4 |
| Morphine × diazepam | 0.2857 | 68 (46) | CXCL8, FGF2, RELA — all `other` | C4 |
| *Fentanyl × midazolam* | *0.2761* | *37 (18)* | *ABCB1, CYP3A4* | *selected* |

Morphine × diazepam shares 68 outcome nodes, nearly twice the selected pair's 37, and 46 survive hub removal. It fails only because its three shared genes are inflammatory and signalling genes that the mechanism classifier does not place in either category. This is the thesis appearing inside the selection step: opioids act at OPRM1, benzodiazepines at GABRA1, so the pairs that converge most strongly on outcomes are exactly the ones with no mechanistic gene node.

Re-ranking the 50 qualifying pairs on non-hub shared nodes alone: fentanyl × midazolam falls to second by 0.0018, behind methadone × diazepam (0.1202). Membership of the top group holds across the choice of metric; being first does not.

Figure 10 shows the hub filter removes the outcomes that matter most. Respiratory insufficiency, coma, apnea and hypoxia are all frequent enough to be filtered as hubs, and all four are what makes this drug class combination dangerous. Nineteen of the 24 are shared by the selected pair. Both filtered and unfiltered counts are reported.

![Figure 10. The hub filter removes the outcomes that matter most. Respiratory insufficiency, coma, apnea and hypoxia are all frequent enough to be filtered as hubs, and all four are what makes this drug class combination dangerous. Nineteen of the 24 are shared by the selected pair. Both filtered and unfiltered counts are reported.](../experiment/fig_hub_tradeoff.png)

CYP3A4 supports the mechanism. Both compounds are substrates, by direct records: fentanyl — "CYP3A4 protein results in increased metabolism of Fentanyl" (PMID 11811955); midazolam — "CYP3A4 protein results in increased hydroxylation of Midazolam" (19 PMIDs) and "CYP3A4 protein results in increased metabolism of Midazolam" (16 PMIDs). Two substrates competing for one enzyme is a pharmacokinetic mechanism by which co-exposure could raise both concentrations. Midazolam is the FDA's designated sensitive index substrate for CYP3A, which is independent confirmation that this enzyme governs its clearance.

ABCB1 does not support it. The two sides are not symmetric: fentanyl — "ABCB1 protein results in increased transport of Fentanyl" (PMID 29669042), substrate; midazolam — "Midazolam results in increased expression of ABCB1 protein" (PMID 8632764), inducer. An inducer raising efflux of a substrate would lower exposure. Counted as a shared node these look like competitors; read as sentences they point in opposite directions. Across the whole grid, 37 of 241 shared-gene cases are discordant, and the pattern is systematic: the opioid is the substrate and the sedative the modulator in almost every case.

**Table 5. The mechanism records for CYP3A4 and ABCB1, with PMIDs. The full 230-row evidence table is in `experiment/table_final_evidence.csv`.**

| Compound | Record | Support |
|---|---|---|
| Fentanyl | "CYP3A4 protein results in increased metabolism of Fentanyl" | PMID 11811955 |
| Midazolam | "CYP3A4 protein results in increased hydroxylation of Midazolam" | 19 PMIDs |
| Midazolam | "CYP3A4 protein results in increased metabolism of Midazolam" | 16 PMIDs |
| Fentanyl | "ABCB1 protein results in increased transport of Fentanyl" | PMID 29669042 |
| Midazolam | "Midazolam results in increased expression of ABCB1 protein" | PMID 8632764 |

The combination is what the databases record, not a clinical finding. The evidence is distributed: fentanyl draws on 11 distinct papers, midazolam on 59; the bias control phenobarbital, by contrast, draws 968 of its 1,225 human genes from a single microarray paper (PMID 19159669). Applying a concentration ceiling — deliberately not added to the pre-registered rule — leaves the top three pairs unchanged at every threshold from none to <0.50; a 0.70 ceiling eliminates every phenobarbital pair.

## 7. Psychiatric association

The outcome layer is not mainly neurological. Of the 563 disease nodes the axis compounds carry, 61 are in MeSH tree F03 (mental disorders), 167 in tree C10 (nervous-system diseases), 18 in both, and 353 — more than half — in neither. The trees overlap, so they are never summed. The outcome layer is largely systemic: cardiovascular, respiratory, gastrointestinal.

Figure 11 shows the psychiatric outcomes recorded for both drug classes, grouped by tree. Nodes were assigned to MeSH tree F03 using CTD's own disease vocabulary, not by keywords in the name; marked nodes also belong to tree C10.

![Figure 11. Psychiatric outcomes recorded for both drug classes. Nodes were assigned to MeSH tree F03 using CTD's own disease vocabulary, not by keywords in the name. Marked nodes also belong to tree C10, which is why the two trees are never summed.](../experiment/fig_psychiatric.png)

29 of the 61 psychiatric nodes are recorded for opioids and sedatives alike, and 350 of the 4,453 pairs share at least one. Most shared: substance withdrawal syndrome (12 opioids, 21 sedatives), disorders of excessive somnolence (6, 12), substance-related disorders (12, 6), amnesia (4, 13), cognition disorders (5, 9). The selected pair shares five: amnesia, cognition disorders, delirium, psychotic disorders, substance withdrawal syndrome.

An early version classified psychiatric outcomes by keywords in the disease name. That conflated "substance-induced psychosis" with "psychomotor agitation", so we replaced it with MeSH tree numbers from CTD's own vocabulary; all 5,075 nodes resolved.

## 8. Individual variation in adverse effects

From ClinPGx clinical annotations, which give variant → gene → drug → evidence level. 65 axis compounds have a ClinPGx entry (28 opioid, 37 sedative); 351 clinical annotations across 73 genes; 17 CPIC guideline annotations across 11 compounds; 6 genes with a CPIC guideline — CYP2B6, CYP2C19, CYP2C9, CYP2D6, CYP3A5, HLA-B. ClinPGx adds 9 genes that CTD did not give us: ADRB2, ANKK1, BDNF-AS, CYP2A7P1, HLA-B, HTR3B, MTHFR, SULT1A4, WBP2NL.

Figure 12 shows genes with ClinPGx variant annotations, ranked by how many axis compounds carry one; genes that are also grid shared nodes in a second colour.

![Figure 12. The gene with the most pharmacogenomic evidence is one this method cannot see. OPRM1 carries variant annotations for eleven axis compounds and never appears as a shared node, because only opioids act on it. An independent database reproduces the structural limit found in Section 5.](../experiment/fig_pharmacogenomics.png)

Of the 160 pairs with a shared gene, 11 have variant annotations on that gene for both compounds. Fentanyl × midazolam leads again, on CYP3A4: six fentanyl variants with a best evidence level of 2A (including rs2242480 and rs2740574) against two midazolam variants at level 3 (rs12721627, rs35599367). The enzyme the two drugs compete for is an enzyme whose activity differs between people.

The gene the method cannot see: genes with variant annotations, by number of axis compounds — OPRM1 11, ABCB1 8, CYP3A4 7, COMT 7, CYP2D6 7, CYP3A5 6, CYP2C19 6, OPRD1 5, UGT2B7 5. OPRM1 ranks first and never appears as a shared node in the grid. Neither do OPRD1, OPRK1 or COMT. They are opioid-side genes, so an opioid × sedative pair cannot share them. An independent database, reached through a different kind of evidence, reproduces the structural limit found in §5. The 2021 CPIC guideline covers exactly these genes — CYP2D6, OPRM1 and COMT — for opioid therapy.

This is for prevention, not treatment. Work of this kind can point towards either treating a poisoning or preventing an interaction; this one answers prevention only. What it yields is which pairs converge, on what, and which patients carry variants in the converging enzyme. It proposes no antidote and no dose.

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

Several mistakes were caught and are reported here for what they bought. CTD's dictionary writes `MESH:D009020`, its interaction file writes `D009020`; the zero rows that resulted led to stripping the prefix, and the alternative conclusion would have been that controlled substances are absent from CTD. The acronyms `PMA`, `DET`, `DOC` and four more matched unrelated chemicals, producing 17,489 false gene rows; reverse-verifying every mapping against the compound's own identifiers caught it. KEGG DRUG writes `Fentanyl (JAN/USP/INN)`, which matched 8 of 320 instead of 165; stripping pharmacopoeia tags before matching corrected it. Counting shared nodes ignores direction: fentanyl is an ABCB1 substrate, midazolam an ABCB1 inducer, which is why the mechanism argument now rests on CYP3A4 alone.

The declared rule excludes the purest case of the thesis: morphine × diazepam shares 68 outcome nodes against the selected pair's 37, and fails C4 alone. The rule and selected pair were left unchanged; this is recorded as conclusion C5b — C1–C4 select the strongest pair visible at both levels, which is the thesis appearing inside the selection step.

KEGG assigns pathways to drugs directly, and those pathways are a classification: fentanyl's are "Opioid analgesics" and "Opioid receptor agonists". Counting those would prove only that opioids are opioids, so the route through genes was used instead. The circular route is named here as a rejected option.

The FDA's table of substrates, inhibitors and inducers lists carbamazepine, phenytoin and rifampin as strong CYP3A inducers; phenobarbital does not appear in it. CTD records phenobarbital as affecting the expression of many genes, and the direction analysis classifies sedatives as modulators. That is a statement about CTD's contents, not an FDA classification.

The repository holds every script, and its README lists them in order with timings. The selection rule was committed before the grid that chose with it, and the conclusions a regenerated report must still reach are pinned in the repository, not left to the writer. The full attempt record is 51 numbered entries in `experiment/attempt_log.md`.

## References

1. INCB Green List (36th ed., 2025) and Yellow List (65th ed., 2026-07). International Narcotics Control Board. <https://www.incb.org/>
2. PubChem. PUG-REST. <https://pubchem.ncbi.nlm.nih.gov/>
3. UniChem. European Bioinformatics Institute. <https://www.ebi.ac.uk/unichem/>
4. ChEMBL. European Bioinformatics Institute. <https://www.ebi.ac.uk/chembl/>
5. DrugBank. <https://go.drugbank.com/>
6. KEGG COMPOUND, DRUG and PATHWAY. Kyoto Encyclopedia of Genes and Genomes. KEGG REST. <https://www.kegg.jp/>
7. Comparative Toxicogenomics Database (CTD). Data downloaded from <https://ctdbase.org/> in December 2026. CTD is supported by NIEHS (Davis AP *et al.* Comparative Toxicogenomics Database's 20th anniversary: update 2025. *Nucleic Acids Res.* 2025. doi:10.1093/nar/gkae883).
8. ClinicalTrials.gov. <https://clinicaltrials.gov/>
9. ClinPGx (formerly PharmGKB). <https://www.clinpgx.org/>
10. iLINCS. <http://www.ilincs.org/>
11. Kanehisa M, Goto S. KEGG: Kyoto Encyclopedia of Genes and Genomes. *Nucleic Acids Res.* 2000;28(1):27–30.
12. U.S. Food and Drug Administration. FDA warns about serious risks and death when combining opioid pain or cough medicines with benzodiazepines; requires its strongest warning. Drug Safety Communication, 31 August 2016. <https://www.fda.gov/drugs/drug-safety-and-availability/fda-drug-safety-communication-fda-warns-about-serious-risks-and-death-when-combining-opioid-pain-or>
13. U.S. Food and Drug Administration. Drug Development and Drug Interactions: Table of Substrates, Inhibitors and Inducers. <https://www.fda.gov/drugs/drug-interactions-labeling/drug-development-and-drug-interactions-table-substrates-inhibitors-and-inducers>
14. Crews KR *et al.* Clinical Pharmacogenetics Implementation Consortium Guideline for CYP2D6, OPRM1, and COMT Genotypes and Select Opioid Therapy. *Clin Pharmacol Ther.* 2021;110(4):888–896. doi:10.1002/cpt.2149. PMID 33387367.
