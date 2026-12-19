# SOURCES — databases, external evidence, and the safety statement

The assignment forbids unsourced material and blogs. Everything cited in the report
must come from this file, from a PubMed id carried in the project's own tables, or
from a database listed below.

---

## 1. Databases used, and how to cite them

| Database | What we asked it for | Access |
|---|---|---|
| **INCB** Green List (36th ed., 2025) and Yellow List (65th ed., 2026-07) | The substance scope: psychotropic substances under the 1971 Convention and narcotic drugs under the 1961 Convention | <https://www.incb.org/> |
| **PubChem** | CID, InChIKey, CAS; BioAssay record counts | PUG-REST, <https://pubchem.ncbi.nlm.nih.gov/> |
| **UniChem** | InChIKey → ChEMBL and DrugBank identifiers | <https://www.ebi.ac.uk/unichem/> |
| **ChEMBL** | Presence of a compound record | <https://www.ebi.ac.uk/chembl/> |
| **DrugBank** | Presence of a drug record (identifier via UniChem) | <https://go.drugbank.com/> |
| **KEGG** COMPOUND, DRUG and PATHWAY | Presence of a compound and a drug record; and the complete human gene-to-pathway map (40,087 links, 9,498 genes, 373 pathways) used to build the pathway level | KEGG REST, <https://www.kegg.jp/> |
| **CTD** | Chemical–gene and chemical–disease records; the MeSH disease vocabulary | <https://ctdbase.org/> |
| **ClinicalTrials.gov** | Count of registered studies naming the substance | <https://clinicaltrials.gov/> |
| **ClinPGx** (formerly PharmGKB) | Variant-level clinical annotations and CPIC guideline annotations | <https://www.clinpgx.org/> |
| **iLINCS** | Transcriptional signature records | <http://www.ilincs.org/> |

### CTD requires attribution — include this sentence

> Comparative Toxicogenomics Database (CTD) data were downloaded from
> <https://ctdbase.org/> in December 2026. CTD is supported by NIEHS
> (Davis AP *et al.* Comparative Toxicogenomics Database's 20th anniversary:
> update 2025. *Nucleic Acids Res.* 2025. doi:10.1093/nar/gkae883).

Files used: `CTD_chem_gene_ixns.csv.gz`, `CTD_chemicals_diseases.csv.gz`,
`CTD_chemicals.csv.gz`, `CTD_diseases.csv.gz`. SHA-256 checksums and retrieval
timestamps are in `data/coverage/`.

### KEGG should be cited too

The pathway level in §5 is built on KEGG's human gene-to-pathway map, so KEGG is
a data source and not merely a coverage check. Cite it in the reference list:

> Kanehisa M, Goto S. KEGG: Kyoto Encyclopedia of Genes and Genomes.
> *Nucleic Acids Res.* 2000;28(1):27–30.

Endpoints used: `rest.kegg.jp/link/pathway/hsa` and `rest.kegg.jp/list/pathway/hsa`,
retrieved December 2026.

**Retrieval window for every database: December 2026.** State this once in §2.

---

## 2. External evidence — verified, cite these

These are the non-database sources required by the assignment. Each was checked
against the issuing body's own page.

### [S1] FDA boxed warning on opioid–benzodiazepine co-prescription

U.S. Food and Drug Administration, Drug Safety Communication, 31 August 2016.
*FDA warns about serious risks and death when combining opioid pain or cough
medicines with benzodiazepines; requires its strongest warning.*
<https://www.fda.gov/drugs/drug-safety-and-availability/fda-drug-safety-communication-fda-warns-about-serious-risks-and-death-when-combining-opioid-pain-or>

The FDA added boxed warnings — its strongest label — to opioid analgesics, opioid
cough products and benzodiazepines, stating that concomitant use may cause profound
sedation, respiratory depression, coma and death.

**Use it in §5**, to establish that the grid's two axes were chosen against a
combination whose danger is established by a regulator, not inferred from our data.
This is what makes the project a test of the method rather than a discovery claim.

### [S2] FDA index substrates for CYP3A

U.S. Food and Drug Administration, *Drug Development and Drug Interactions: Table
of Substrates, Inhibitors and Inducers.*
<https://www.fda.gov/drugs/drug-interactions-labeling/drug-development-and-drug-interactions-table-substrates-inhibitors-and-inducers>

The FDA designates **midazolam and triazolam** as the sensitive index substrates for
CYP3A — a sensitive index substrate being one whose AUC rises at least five-fold
with a strong index inhibitor.

**Use it twice.**
1. **In §6**, as independent confirmation that CYP3A4 governs midazolam clearance.
   The mechanism argument then rests on a regulatory designation, not only on
   CTD rows.
2. **In §6 or §9**, to explain the project's own artefact: 99 of the 110 gene rows
   for the selected pair are nested statements with a third chemical as subject,
   precisely because midazolam is the standard probe and therefore appears in
   hundreds of third-party interaction studies. A data artefact with a regulatory
   explanation.

### [S3] CPIC guideline for CYP2D6, OPRM1 and COMT in opioid therapy

Crews KR *et al.* Clinical Pharmacogenetics Implementation Consortium Guideline for
CYP2D6, OPRM1, and COMT Genotypes and Select Opioid Therapy.
*Clin Pharmacol Ther.* 2021;110(4):888–896. doi:10.1002/cpt.2149.
PMID 33387367. <https://pubmed.ncbi.nlm.nih.gov/33387367/>

**Use it in §8.** The guideline covers CYP2D6, OPRM1 and COMT — the same three genes
that top our ClinPGx ranking — which corroborates [C9] from a body that issues
prescribing recommendations.

---

## 3. One thing we checked and could not confirm — do not claim it

The FDA's table of substrates, inhibitors and inducers lists **carbamazepine,
phenytoin and rifampin** as strong CYP3A inducers. **Phenobarbital does not appear
in it** (primidone is listed as a moderate inducer on a separate FDA page).

CTD records phenobarbital as affecting the expression of many genes, and our
direction analysis classifies sedatives as modulators. That is a statement about
CTD's contents. The report must **not** attribute a CYP3A inducer classification to
the FDA. If §6 discusses sedative enzyme induction, it says "CTD records…".

This negative check belongs in §9 as an example of verifying a citation rather than
assuming one.

---

## 4. Papers cited through the data

`experiment/table_final_evidence.csv` carries **357 distinct PubMed ids** across 230
rows, each with its URL. The report does not list them. It cites the file, and
quotes individual PMIDs only where a specific record is discussed:

| Record | PMID |
|---|---|
| CYP3A4 increases metabolism of fentanyl | 11811955 |
| ABCB1 increases transport of fentanyl | 29669042 |
| Midazolam increases expression of ABCB1 protein | 8632764 |
| Phenobarbital microarray study behind 968 of its 1,225 gene nodes | 19159669 |
| AKR1C1–4 shared by both benzodiazepine controls, single source | 11995921 |

---

## 5. Safety statement — include verbatim, in §1 or as a footnote

> **Scope and safety.** This is an analysis of public data and published literature.
> It does not involve the purchase, synthesis, handling or administration of
> controlled substances, nor self-experimentation, nor any search for combinations
> or doses that would increase toxicity. The combination identified here is a
> recognised clinical interaction, reported as a test of the method; it is not a new
> risk finding, not a treatment, not a clinically validated antidote, and must not
> be used for poisoning response or any medication decision.

---

## 6. Citation format

Numbered references at the end of the report, in order of first appearance.
Databases cited inline by name with the retrieval month; papers by PMID or DOI.
No URL shorteners. Every URL in this file is live as of December 2026 and should be
reproduced in full.
