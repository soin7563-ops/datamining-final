# Shared Biological Nodes Between Opioids and Sedatives: An Evidence Network Built from Ten Public Databases

*An analysis of public records for INCB-controlled substances. Data retrieved December 2026. Figures produced with matplotlib by the scripts in `experiment/`.*

## 1. Summary

Two classes of controlled substances act through different receptors but produce a recognised dangerous combination. This report tests whether an evidence network built from public databases can detect that convergence, and what level of biological organisation is required for it to appear.

The study covers opioids and sedatives listed by the International Narcotics Control Board — a regulator that has already issued a boxed warning against combining them, so whether the network catches the combination can be measured against a known answer.

We joined ten public databases on identifiers, counted what pairs of substances have in common at three levels — genes, pathways, and recorded disease outcomes — and found that the answer depends entirely on what kind of thing is being counted. At the gene level, 3.6% of pairs share a node; at the outcome level, 13.2% do. The gap is structural, not a data gap.

The declared combination is fentanyl with midazolam. Both are CYP3A4 substrates, so they compete for the same metabolising enzyme — a pharmacokinetic mechanism by which co-exposure raises concentrations of both.

**Scope and safety.** This is an analysis of public data and published literature. It does not involve the purchase, synthesis, handling or administration of controlled substances, nor self-experimentation, nor any search for combinations or doses that would increase toxicity. The combination identified here is a recognised clinical interaction, reported as a test of the method; it is not a new risk finding, not a treatment, not a clinically validated antidote, and must not be used for poisoning response or any medication decision.

*This is a study of what joined public records can and cannot show about a combination whose hazard is already established. The class was chosen because a regulator has already ruled on it; the individual pair was chosen by a rule declared in advance. The report does not claim to have discovered that this drug class combination is dangerous.*

## 2. Databases and what was extracted

Ten databases were queried for the same 320 compounds derived from the INCB lists, and they returned very different amounts. ChEMBL held a record for 251; iLINCS for 22. Figure 1 shows the full distribution; four compounds appear in none of the ten.

![Figure 1. Ten databases, unequal coverage of the same 320 substances. ChEMBL holds a record for 251; iLINCS for 22. Four compounds appear in none of the ten.](../experiment/fig_coverage_by_db.png)

**Table 1. Ten databases and their coverage of the 320 compounds.**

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

Coverage is uneven across substance families. Figure 2 shows every query and what it returned, using four distinct labels rather than a single "no data" column.

![Figure 2. Every query, and what it returned. A cell is coloured by outcome: a record found, a confirmed absence, an identifier that could not be resolved, or a failed request. These are never collapsed into "no data", because three of them mean different things.](../experiment/fig_coverage_matrix.png)

The table holds one row per database, but what the labels mean matters more than the column count. Four labels appear in the matrix: an integer means a record was found; `0` means a record was queried and absent; `ID?` means the identifier could not be resolved; `FAIL` means the request failed. These are not interchangeable. Four UniChem failures were retried, and three of the four held real records — recording them as `0` would have been wrong.

CTD inclusion tracks how long a substance has been known. Benzodiazepines are in CTD for 97% of compounds; nitazenes for 27%. Of the 35,733 chemical-gene rows kept for the axis compounds, 5,842 — 16.3% — are human records, and only 318 of those, 5.4%, are binding evidence. The network is mostly expression evidence, not binding evidence.

Four compounds appear in no database at all. 140 appear in five or more. The empty compounds are kept in the axes, because the distribution is itself a result.

## 3. How records from different databases were joined

Each database writes the same substance differently. Fentanyl appears as PubChem CID 3345, CAS 437-38-7, ChEMBL CHEMBL596, and KEGG DRUG D00320 — and has no KEGG COMPOUND record, so even its name count is not fixed. Until those are joined, the ten databases hold ten strangers.

Figure 3 shows the joins. Solid arrows carry identifier matches; the dashed arrow marks four databases queried by name because their identifier fields were incomplete or empty.

![Figure 3. The joins, and the identifier that carried each one. Every database writes the same substance differently, so a join is a decision that two records denote the same thing, and an identifier is the evidence for that decision. Solid arrows are identifier joins; the dashed arrow marks four databases with no usable identifier, queried by name. The three numbered points are what name matching alone would have returned.](../experiment/fig_linking_method.png)

The joins: the INCB list resolved to PubChem CIDs by CAS, then to ChEMBL and DrugBank through InChIKey via UniChem — 251 and 185 compounds reached. The CTD mapping went the reverse way, CID to CAS to exact name, then back-verified; 223 accepted, 97 rejected.

Three name-matching failures are instructive because each one would have produced a wrong answer, and each was caught the same way — by a count that contradicted prior knowledge.

The CTD dictionary writes disease identifiers as `MESH:D009020`, but its interaction file writes the same identifier as `D009020`. A literal match returned zero rows; stripping the prefix recovered them. Without it, the conclusion would have been that controlled substances are absent from CTD.

The second failure was acronym collision. `PMA` matched Phenylmercuric Acetate, `DET` matched DEET, `DOC` matched Docetaxel, and four more. The result was 17,489 false gene rows; a rare designer drug would have outranked morphine. Reverse-verification against each compound's own identifiers eliminated them.

The third was pharmacopoeia tags. KEGG DRUG writes `Fentanyl (JAN/USP/INN)`; the parenthesised suffixes are not part of the substance name. Without stripping them, eight of 320 compounds matched instead of 165.

Each failure was caught because a number contradicted what was already known: rare new substances cannot have more gene records than morphine.

Identifier matching was the weaker choice where a database left its identifier fields empty. iLINCS fills the `cid` field for none of the 320 compounds, and `pubChemID` only partly. Diazepam returns 23 records by name, zero by `cid`, and 11 by `pubChemID`. The rule "join on identifiers, not names" holds only when the database has populated its identifier fields.

The ClinPGx-to-CTD bridge used the NCBI GeneID that ClinPGx publishes for each gene. All 73 genes carry one, and 73 matched. The cross-reference did not beat symbol matching: there were zero genes where the identifiers matched and the symbols did not. Its value was that the join could be verified, not that it joined more. It also revealed that ClinPGx fills its CTD-specific cross-reference for only 65 of 73 genes, four of the missing ones — ANKS1B, CACNA1E, NECTIN4, NGF — present in the CTD data under their NCBI id. The cross-reference named after the target database was less complete than the shared identifier.

**Table 2. Each join, the identifier that carried it, and the result.**

| Join | Identifier used | Result |
|---|---|---|
| INCB → PubChem | CAS, then CID | 320 / 320 |
| PubChem → ChEMBL, DrugBank | InChIKey via UniChem | 251 / 185 |
| INCB → CTD chemical | CID → CAS → exact name, then reverse-verified | 223 accepted / 97 rejected |
| CTD → MeSH disease tree | DiseaseID | 5,075 / 5,075, none unresolved |
| CTD ↔ ClinPGx gene | NCBI GeneID published by ClinPGx | 73 / 73 |

The definition of a node — a gene, a biological pathway, or a disease, the things two substances can have in common — follows from what the join produces. It is introduced here because the next section counts them.

## 4. What the network covers, and where it is empty

Once the compounds were mapped into CTD, the coverage gradient by substance family was the first thing the data showed. Figure 4 displays it.

![Figure 4. Coverage tracks how long a substance has been known. CTD holds records for 97% of benzodiazepines and 27% of nitazenes. Nitazenes are registered in KEGG COMPOUND (82%) and almost nowhere else: chemically catalogued, biologically undocumented.](../experiment/fig_coverage_by_family.png)

Benzodiazepines are in CTD for 97% of compounds; barbiturates for 90%; synthetic cathinones for 79%; synthetic cannabinoids for 71%; fentanyl analogues for 59%; nitazenes for 27%. Newer substances are emptier. Nitazenes are registered in KEGG COMPOUND (82%) and almost nowhere else — chemically catalogued, biologically undocumented. The inverse pattern for barbiturates in KEGG DRUG — 50% in COMPOUND, 100% in DRUG — and benzodiazepines — 38% in COMPOUND, 85% in DRUG — is deliberate: COMPOUND carries metabolic-pathway context, DRUG carries target and metabolism annotation, and they tell different parts of the story.

Four compounds appear in no database at all. They remain in the axis roster, because knowing where the network is empty is part of knowing what it covers.

## 5. The grid: 4,453 pairs at three levels

With the records joined, all 4,453 pairs can be counted at once — and the two levels disagree.

Think of two delivery routes that end at the same address. The endpoints coincide, but the routes themselves share no street. One level up, a district map shows that both routes pass through the same neighbourhood even though they use different roads. The gene level is the street-level count; the pathway level is the neighbourhood; the outcome level is the destination. Two drugs that reach the same outcome through different receptors leave no shared gene, may share a pathway, and will share an outcome.

The grid is the full set of 73 opioids × 61 sedatives = 4,453 pairs, each one examined. Compounds with no evidence are kept in the axes, because the distribution is itself a result. The axes are an explicit roster, one compound per line, in `experiment/grid_axes.csv`.

Figure 5 states the result in one image.

![Figure 5. Convergence becomes visible one level above the gene. The same 4,453 pairs, counted three times: 3.6% share a gene, 9.3% a KEGG pathway, 13.2% a recorded outcome. The white rules give the counts with the 24 most frequent nodes removed, and the order is unchanged. The pathway layer is derived from the gene layer and is therefore a coarser projection of the same records, not independent evidence.](../experiment/fig_three_levels.png)

**Table 3. The three levels, with and without the hub filter.**

| Level | Shared nodes | % | Shared nodes (no hubs) | % |
|---|---:|---:|---:|---:|
| Gene | 160 | 3.6% | 160 | 3.6% |
| Pathway | 413 | 9.3% | 220 | 4.9% |
| Outcome (disease) | 587 | 13.2% | 307 | 6.9% |

The pre-registered selection rule was written down and committed before the grid that chose with it was built; the order of the work records that. The rule required, in order: both sides have at least five human genes and five disease nodes; a shared disease node survives hub removal; at least one shared node carries independent PubMed support; and at least one shared gene is classified pharmacokinetic or pharmacodynamic.

The pathway layer is derived from the gene layer. Compound → human CTD genes → KEGG human pathways. The whole human gene-to-pathway map was taken in two KEGG calls: 40,087 links, 9,498 human genes, 373 pathways. Of the 1,379 distinct human genes recorded for the axis compounds, 841 — 61.0% — carry at least one KEGG pathway, giving pathway sets for 46 of the 134 axis compounds. The pathway layer is a coarser projection of the same records, not independent evidence. It is reported as analysis, not as part of the selection — the selection rule was defined on the gene and outcome levels only.

KEGG's own drug pathways were rejected as circular. For fentanyl (D00320), KEGG assigns `map07039 Opioid analgesics` and `map07224 Opioid receptor agonists` — a drug classification, not biology. Counting shared nodes on those would have shown only that opioids are opioids. The route through genes is the non-circular one.

The gradient is monotonic with or without hub removal, so it is not an artefact of a few very common nodes. No hub filter was ever defined at the gene level, so that row is unchanged by construction.

**Figure 6. The receptors are in the data; they are never shared.** Fifteen receptor and transporter genes are recorded for the axis compounds. Six — the four opioid receptors among them — appear only for opioids; nine, eight of them GABA-A subunits, appear only for sedatives. None appears for both.

![Figure 6. The receptors are in the data; they are never shared. Fifteen receptor and transporter genes are recorded for the axis compounds. Six — the four opioid receptors among them — appear only for opioids; nine, eight of them GABA-A subunits, appear only for sedatives. None appears for both. This is the structural reason a method that counts shared genes cannot see convergence reached through different receptors.](../experiment/fig_receptor_split.png)

This is the direct evidence for why the gene layer cannot see the combination. OPRM1 is recorded for 7 opioids and no sedative; GABRA1 for 4 sedatives and no opioid. The receptors were in the collected data the whole time; they simply never co-occur. The same pairs, counted on KEGG pathways, share `hsa04080 Neuroactive ligand-receptor interaction` — the pathway that contains both OPRM1 and GABRA1 — in 90 cases, 56 of which share no gene. That is the convergence the gene level cannot represent, made countable. The separation in Figure 6 is observed, not assumed.

**Figure 7. The two levels do not agree, and the controls show why.** Diazepam × flunitrazepam share a receptor and sit high on the gene axis. Fentanyl × midazolam share an outcome reached through different receptors and sit high on the outcome axis. The 3,808 pairs with no shared node at either level are omitted rather than crowded onto the origin.

![Figure 7. The two levels do not agree, and the controls show why. Diazepam × flunitrazepam share a receptor and sit high on the gene axis. Fentanyl × midazolam share an outcome reached through different receptors and sit high on the outcome axis. The 3,808 pairs with no shared node at either level are omitted rather than crowded onto the origin.](../experiment/fig_level_inversion.png)

The two pre-registered controls invert on the two levels, confirming the structural claim from a direction fixed before any result was seen. Diazepam × flunitrazepam — same target, GABA-A — share a gene Jaccard of 0.2273 but a disease Jaccard of only 0.1096. Fentanyl × midazolam — different targets, same outcome — share a gene Jaccard of 0.1000 but a disease Jaccard of 0.2761. Phenobarbital × THC — no known relation, both heavily studied — sits low on both, at 0.0697 and 0.1122. The controls were chosen before any result was seen.

**Figure 8. The same 4,453 pairs, counted at two levels.** Both panels use one scale, so the gene panel's emptiness is the finding rather than an artefact of scaling.

![Figure 8. The same 4,453 pairs, counted at two levels. Both panels use one scale, so the gene panel's emptiness is the finding rather than an artefact of scaling. Rows and columns are grouped by subclass; the per-compound subclass is in `experiment/grid_axes.csv`.](../experiment/fig_grid_two_levels.png)

Shared genes, by how many pairs carry them, are almost all metabolic. CYP3A4 is shared by 128 pairs; CYP3A5 by 8; CYP2D6 by 6; ABCB1 by 6. The only pharmacodynamic gene shared by any pair is KCNH2, a cardiac channel, in four. No pair in the grid shares a CNS receptor.

Of the 4,453 pairs, 160 share at least one gene, 587 share at least one disease node, 102 share both, and 3,808 share neither. The two-level result raises an obvious question — if the outcome level sees the convergence and the gene level does not, where between them does it become visible? The pathway level is that intermediate layer, and 257 pairs share a pathway while sharing no gene.

## 6. The selected combination and its evidence

Across the whole grid, the gene level catches only metabolic shared nodes — never neural ones. Figure 9 shows this at the scale of every pair.

![Figure 9. Shared genes are metabolic, not neural. CYP3A4 is shared by 128 pairs. The only pharmacodynamic gene shared by any pair is KCNH2, a cardiac channel, in four. No pair in the grid shares a CNS receptor.](../experiment/fig_mechanism_split.png)

That setup matters because the selected pair's evidence is metabolic. The declared rule, applied to all 4,453 pairs, narrows as follows.

**Table 4. The C1–C4 funnel, and the selected pair's node counts.**

| Filter | Pairs remaining |
|---|---:|
| All pairs | 4,453 |
| C1 — both sides have ≥5 human genes and ≥5 disease nodes | 80 |
| C2 — a shared disease node survives hub removal | 67 |
| C3 — at least one shared node has independent PubMed support | 67 |
| C4 — at least one shared gene is classified pharmacokinetic or pharmacodynamic | 50 |

Ranked by disease-level Jaccard, the first is fentanyl × midazolam (0.2761). Fentanyl carries 14 human gene nodes, midazolam 8, with 2 shared — CYP3A4 and ABCB1. Their disease nodes are 91 and 80, with 37 shared; 18 survive hub removal and 17 carry independent PubMed support.

Two pairs score higher and were excluded. Pethidine × midazolam reaches 0.2885 with 30 shared disease nodes (15 non-hub) but shares no gene — fails C1 and C4. Morphine × diazepam reaches 0.2857 with 68 shared disease nodes, nearly twice the selected pair's 37, and 46 survive hub removal, but its three shared genes — CXCL8, FGF2, RELA — are inflammatory and signalling genes the classifier places in neither category, so it fails C4 alone. This is the thesis appearing inside the selection step, not a defect in the rule. Opioids act at OPRM1, benzodiazepines at GABRA1; the pairs that converge hardest on outcomes are the ones with no mechanistic gene node. The rule selects the strongest pair *visible at both levels*, not the strongest pair.

Re-ranking the 50 qualifying pairs on non-hub shared nodes alone moves fentanyl × midazolam to second, by 0.0018 — 0.1184 behind methadone × diazepam at 0.1202. The top group does not change with the choice of metric; being first does.

**Figure 10. The hub filter removes the outcomes that matter most.** Respiratory insufficiency, coma, apnea and hypoxia are all frequent enough to be filtered as hubs, and all four are what makes this drug class combination dangerous. Nineteen of the 24 are shared by the selected pair.

![Figure 10. The hub filter removes the outcomes that matter most. Respiratory insufficiency, coma, apnea and hypoxia are all frequent enough to be filtered as hubs, and all four are what makes this drug class combination dangerous. Nineteen of the 24 are shared by the selected pair. Both filtered and unfiltered counts are reported.](../experiment/fig_hub_tradeoff.png)

The top 24 disease nodes by frequency include respiratory insufficiency (6th, 22 compounds), coma (7th, 21), apnea (15th, 15), and hypoxia (17th, 14) — exactly the outcomes that make this combination dangerous. Nineteen of the 24 are shared by the selected pair. Both filtered and unfiltered counts are reported.

The mechanism rests on CYP3A4. Both compounds are substrates, by direct records: fentanyl — "CYP3A4 protein results in increased metabolism of Fentanyl" (PMID 11811955); midazolam — "CYP3A4 protein results in increased hydroxylation of Midazolam" (19 PMIDs) and "CYP3A4 protein results in increased metabolism of Midazolam" (16 PMIDs). Two substrates competing for one enzyme is a pharmacokinetic mechanism by which co-exposure raises concentrations of both above the level either dose alone produces. The FDA designates midazolam as the sensitive index substrate for CYP3A, which is independent confirmation that this enzyme governs its clearance.

ABCB1 does not support the mechanism. The two sides are not symmetric: fentanyl is an ABCB1 substrate ("ABCB1 protein results in increased transport of Fentanyl", PMID 29669042), but midazolam is an ABCB1 inducer ("Midazolam results in increased expression of ABCB1 protein", PMID 8632764). An inducer raising efflux of a substrate would lower exposure. Counted as a shared node these look alike; read as sentences they point in opposite directions. This is direction-blindness across the grid: of 241 shared-gene cases, 138 are concordant, 37 discordant, 66 undetermined. Twenty of the 160 pairs carry at least one discordant gene, and the pattern is systematic — the opioid is the substrate, the sedative the modulator, in almost every case.

**Table 5. The mechanism records for CYP3A4 and ABCB1, with PMIDs.**

| Compound | Record | Support |
|---|---|---|
| Fentanyl | "CYP3A4 protein results in increased metabolism of Fentanyl" | PMID 11811955 |
| Midazolam | "CYP3A4 protein results in increased hydroxylation of Midazolam" | 19 PMIDs |
| Midazolam | "CYP3A4 protein results in increased metabolism of Midazolam" | 16 PMIDs |
| Fentanyl | "ABCB1 protein results in increased transport of Fentanyl" | PMID 29669042 |
| Midazolam | "Midazolam results in increased expression of ABCB1 protein" | PMID 8632764 |

The evidence for the selected pair is distributed. Fentanyl draws on 11 distinct papers across its 14 human genes; midazolam on 59 across 8. The bias control, phenobarbital, carries 1,225 human genes but 968 of them — 79% — come from a single microarray paper (PMID 19159669). Node count is not evidence volume. The full evidence table holds 230 rows for the selected pair — 110 gene, 105 disease, 15 variant — citing 357 distinct papers (`experiment/table_final_evidence.csv`).

A concentration ceiling — deliberately not added to the pre-registered rule, because changing a gate after seeing results is what the pre-registration prevents — leaves the top three pairs unchanged at every threshold. A 0.70 ceiling eliminates every phenobarbital pair, showing the measure detects the bias it was meant to detect.

## 7. Psychiatric association

Classifying the 563 disease nodes the axis compounds carry by MeSH tree number — F03 for mental disorders, C10 for nervous-system diseases — rather than by keywords in the disease name shows that the outcome layer is largely systemic. Psychiatric outcomes recorded for both drug classes are shown in Figure 11.

![Figure 11. Psychiatric outcomes recorded for both drug classes. Nodes were assigned to MeSH tree F03 using CTD's own disease vocabulary, not by keywords in the name. Marked nodes also belong to tree C10, which is why the two trees are never summed.](../experiment/fig_psychiatric.png)

Of the 563 nodes, 61 are in F03, 167 in C10, 18 in both, and 353 in neither. More than half are neither psychiatric nor neurological. The outcome layer is cardiovascular, respiratory, gastrointestinal — systemic. The two trees overlap in 18 nodes, so they are never summed. This corrects the project's own framing: "neurotoxicity evidence network" was narrower than the data.

Twenty-nine of the 61 psychiatric nodes are recorded for opioids and sedatives alike, and 350 of the 4,453 pairs share at least one. Most shared: substance withdrawal syndrome (12 opioids, 21 sedatives), disorders of excessive somnolence (6, 12), substance-related disorders (12, 6), amnesia (4, 13), cognition disorders (5, 9). The selected pair shares five: amnesia, cognition disorders, delirium, psychotic disorders, substance withdrawal syndrome.

## 8. Individual variation in adverse effects

ClinPGx clinical annotations give variant → gene → drug → evidence level. Of the 160 pairs with a shared gene, 11 have variant annotations on that gene for both compounds. Fentanyl × midazolam leads again, on CYP3A4: six fentanyl variants with a best evidence level of 2A — including rs2242480 and rs2740574 — against two midazolam variants at level 3 (rs12721627, rs35599367). The enzyme the two drugs compete for is an enzyme whose activity differs between people.

Figure 12 shows which genes carry variant annotations and which of those are also grid shared nodes.

![Figure 12. The gene with the most pharmacogenomic evidence is one this method cannot see. OPRM1 carries variant annotations for eleven axis compounds and never appears as a shared node, because only opioids act on it. An independent database reproduces the structural limit found in Section 5.](../experiment/fig_pharmacogenomics.png)

Of the 351 clinical annotations across 73 genes, 17 are CPIC guideline annotations across 11 compounds. The genes with a CPIC guideline are CYP2B6, CYP2C19, CYP2C9, CYP2D6, CYP3A5, and HLA-B. ClinPGx adds 9 genes that CTD did not give the project: ADRB2, ANKK1, BDNF-AS, CYP2A7P1, HLA-B, HTR3B, MTHFR, SULT1A4, WBP2NL.

Genes with variant annotations, ranked by how many axis compounds carry them, place OPRM1 first — 11 compounds. ABCB1 follows with 8, then CYP3A4, COMT, CYP2D6, and CYP3A5 with 7, 7, 7, and 6. OPRM1 ranks first and never appears as a shared node in the grid, because only opioids act on it. Neither do OPRD1, OPRK1, or COMT. They are opioid-side genes, so an opioid × sedative pair cannot share them. An independent database, reached through a different kind of evidence — variant annotations rather than shared nodes — reproduces the structural limit found in Section 5. The 2021 CPIC guideline covers exactly these genes — CYP2D6, OPRM1, and COMT — for opioid therapy, which corroborates the finding from a body that issues prescribing recommendations.

This is what this kind of work is for. It can point towards either treating a poisoning or preventing an interaction. This one answers prevention only. It yields which pairs converge, on what, and which patients carry variants in the converging enzyme. It proposes no antidote and no dose, and the safety note in Section 1 already rules that out.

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

Several things went wrong and were caught. A CTD dictionary prefix mismatch returned zero rows; stripping the prefix recovered them — without it, the conclusion would have been that controlled substances are absent from CTD. Acronym collision — `PMA`, `DET`, `DOC` and four more — produced 17,489 false gene rows; reverse-verification against each compound's own identifiers eliminated them. KEGG pharmacopoeia tags — `Fentanyl (JAN/USP/INN)` — matched eight of 320 instead of 165; stripping the suffixes fixed it. Each failure was caught because a number contradicted prior knowledge.

Grid axes were first derived by regular expressions over compound names — the same method the project had called unreliable — and were gated on having evidence, contradicting the project's own rule. They were replaced with a hand-curated roster. Psychiatric outcomes were first classified by keywords in the disease name, conflating "substance-induced psychosis" with "psychomotor agitation"; replacing it with MeSH tree numbers from CTD's vocabulary resolved all 5,075 nodes.

Counting shared nodes ignores direction. Fentanyl is an ABCB1 substrate; midazolam is an ABCB1 inducer. The project added a direction verdict per shared gene, and the mechanism argument now rests on CYP3A4 alone. The declared rule excludes the purest case of the project's own thesis — morphine × diazepam shares 68 outcome nodes and fails C4 alone — and the rule and pair were left unchanged; it is recorded as C5b.

Two output tables changed between runs with no input change. The pathway hub cut used `Counter.most_common(24)`, whose tie order follows set iteration and therefore the run's string hash seed; the counts were identical and only the example names moved. Ranking was pinned to count descending, then pathway ID, and the pipeline was run twice with all 18 output CSVs byte-identical.

The FDA's table of substrates, inhibitors, and inducers lists carbamazepine, phenytoin, and rifampin as strong CYP3A inducers. Phenobarbital does not appear in it. CTD records phenobarbital as affecting the expression of many genes, and the direction analysis classifies sedatives as modulators — a statement about CTD's contents, not a regulatory classification.

The selection rule was committed before the grid that chose with it, and the order of the work records that. The repository holds every script, its README lists them in order with timings, and the conclusions a regenerated report must still reach are pinned in the repository — in `skill/FINDINGS.md` — not left to the writer.

## References

1. U.S. Food and Drug Administration. FDA warns about serious risks and death when combining opioid pain or cough medicines with benzodiazepines; requires its strongest warning. Drug Safety Communication, 31 August 2016. <https://www.fda.gov/drugs/drug-safety-and-availability/fda-drug-safety-communication-fda-warns-about-serious-risks-and-death-when-combining-opioid-pain-or>
2. U.S. Food and Drug Administration. Drug Development and Drug Interactions: Table of Substrates, Inhibitors and Inducers. <https://www.fda.gov/drugs/drug-interactions-labeling/drug-development-and-drug-interactions-table-substrates-inhibitors-and-inducers>
3. Crews KR, et al. Clinical Pharmacogenetics Implementation Consortium Guideline for CYP2D6, OPRM1, and COMT Genotypes and Select Opioid Therapy. *Clin Pharmacol Ther.* 2021;110(4):888–896. doi:10.1002/cpt.2149. PMID 33387367.
4. Comparative Toxicogenomics Database (CTD) data were downloaded from <https://ctdbase.org/> in December 2026. CTD is supported by NIEHS (Davis AP *et al.* Comparative Toxicogenomics Database's 20th anniversary: update 2025. *Nucleic Acids Res.* 2025. doi:10.1093/nar/gkae883).
5. Kanehisa M, Goto S. KEGG: Kyoto Encyclopedia of Genes and Genomes. *Nucleic Acids Res.* 2000;28(1):27–30.
