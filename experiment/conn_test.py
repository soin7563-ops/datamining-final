"""각 공개 DB의 접속 가능 여부만 확인한다. 실제 수집은 하지 않는다."""
import json
import sys
import time
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
UA = {"User-Agent": "coursework-db-connectivity-check/1.0"}

# 디아제팜 CID 3016, 모르핀 CID 5288826 — 접속 확인용 고정 예시
TESTS = [
    ("PubChem PUG REST (속성)",
     "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/3016/property/MolecularFormula/JSON"),
    ("PubChem BioAssay 건수",
     "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/3016/assaysummary/JSON"),
    ("ChEMBL REST",
     "https://www.ebi.ac.uk/chembl/api/data/molecule.json?molecule_structures__standard_inchi_key=AAOVKJBEBIDNHE-UHFFFAOYSA-N&limit=1"),
    ("ClinicalTrials.gov API v2",
     "https://clinicaltrials.gov/api/v2/studies?query.intr=diazepam&countTotal=true&pageSize=1"),
    ("KEGG REST",
     "https://rest.kegg.jp/find/compound/diazepam"),
    ("UniProt REST",
     "https://rest.uniprot.org/uniprotkb/search?query=accession:P08684&format=json&size=1"),
    ("STRING API",
     "https://string-db.org/api/json/get_string_ids?identifiers=CYP3A4&species=9606"),
    ("Reactome ContentService",
     "https://reactome.org/ContentService/search/query?query=CYP3A4&species=Homo%20sapiens&cluster=true"),
    ("CTD batch query",
     "https://ctdbase.org/tools/batchQuery.go?inputType=chem&inputTerms=D003975&report=genes_curated&format=json"),
    ("AOP-Wiki (웹)",
     "https://aopwiki.org/aops/10"),
    ("iLINCS API",
     "https://www.ilincs.org/api/SignatureMeta?filter=%7B%22where%22%3A%7B%22compound%22%3A%22haloperidol%22%7D%2C%22limit%22%3A1%7D"),
    ("ClinPGx",
     "https://api.clinpgx.org/v1/data/gene?symbol=CYP3A4&view=base"),
    ("NCBI E-utilities",
     "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term=diazepam&retmax=1&retmode=json"),
]

for name, url in TESTS:
    t0 = time.time()
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=25) as r:
            body = r.read(400)
            dt = time.time() - t0
            print(f"OK    {r.status}  {dt:5.2f}s  {name}")
            print(f"        {body[:150]!r}")
    except urllib.error.HTTPError as e:
        print(f"HTTP  {e.code}  {'':5}   {name}  ({e.reason})")
    except Exception as e:
        print(f"FAIL        {'':5}   {name}  ({type(e).__name__}: {str(e)[:90]})")
    time.sleep(0.4)
