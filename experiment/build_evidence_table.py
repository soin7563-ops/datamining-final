"""지목된 조합의 최종 근거표. 행마다 출처를 끝까지 적는다.

공지 보고서 필수 항목 3 — "최종적으로 찾아낸 조합에 대한 설명(왜 상승작용이
나타날 가능성이 있는지)" 의 뒷받침이다.

행마다 적는 것
  어느 DB 에서, 어떤 식별자로, 어느 종에서, 어떤 종류의 작용으로,
  어떤 논문(PMID)에 근거해, 언제 받아온 기록인가.

요약하지 않는 이유
  CTD 의 `Interaction` 원문을 그대로 싣는다. 축 물질 유전자 행의 23.1% 가
  `[...]` 로 제3의 물질 작용을 감싼 중첩 문장이고, 그런 행은 주어가 우리 물질이
  아닐 수 있다. 작용 유형만 요약해 실으면 그 사실이 사라진다.

출력
  experiment/table_final_evidence.csv
"""
import collections
import csv
import io
import pathlib
import sys
from datetime import date

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = pathlib.Path(__file__).resolve().parents[1]
COV, EXP = ROOT / "data" / "coverage", ROOT / "experiment"

PAIR = [("C027", "FENTANYL"), ("C043", "MIDAZOLAM")]
IDS = {c for c, _ in PAIR}
NAME = dict(PAIR)
TODAY = date.today().isoformat()
PM = "https://pubmed.ncbi.nlm.nih.gov/"


def read(p):
    with io.open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


hub = {h["DiseaseID"] for h in read(EXP / "table_hub_diseases.csv")
       if h["is_hub_at_24"] == "1"}
tree = {t["DiseaseID"]: t for t in read(COV / "ctd_disease_tree.csv")}
mesh = {r["compound_id"]: r["ctd_mesh_id"]
        for r in read(COV / "ctd_chemical_map_verified.csv")}
cov = {r["compound_id"]: r for r in read(COV / "coverage_raw.csv")}

rows = []

# ---- 1. 공통 유전자 ------------------------------------------------------------
gene_rows = collections.defaultdict(list)
gsets = collections.defaultdict(set)
with io.open(COV / "ctd_chem_gene.csv", encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        if r["compound_id"] not in IDS or r["Organism"] != "Homo sapiens":
            continue
        gid = (r["GeneID"] or "").strip()
        if gid:
            gsets[r["compound_id"]].add(gid)
            gene_rows[(r["compound_id"], gid)].append(r)

shared_genes = gsets["C027"] & gsets["C043"]
for gid in sorted(shared_genes, key=int):
    for cid, nm in PAIR:
        for r in gene_rows[(cid, gid)]:
            rows.append({
                "node_type": "gene",
                "node_id": f"NCBI GeneID:{gid}",
                "node_name": r["GeneSymbol"],
                "compound": nm,
                "compound_id_internal": cid,
                "compound_identifier": f"PubChem CID:{cov[cid]['cid']}",
                "species": r["Organism"],
                "relation_type": r["InteractionActions"],
                # 원문 그대로. 중첩 문장인지 독자가 직접 볼 수 있어야 한다.
                "evidence_text": r["Interaction"],
                "nested_statement": int("[" in (r["Interaction"] or "")),
                "pmids": r["PubMedIDs"],
                "pmid_urls": " ".join(PM + p for p in (r["PubMedIDs"] or "").split("|") if p),
                "source_db": "CTD",
                "source_record": f"MESH:{mesh.get(cid,'')}",
                "source_url": f"https://ctdbase.org/detail.go?type=chem&acc={mesh.get(cid,'')}",
                "is_hub_node": "",
                "mesh_tree": "",
                "retrieved_at": TODAY,
            })

# ---- 2. 공통 질환 (marker/mechanism) -------------------------------------------
dis_rows = collections.defaultdict(list)
dsets = collections.defaultdict(set)
with io.open(COV / "ctd_chem_disease.csv", encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        if r["compound_id"] not in IDS:
            continue
        tags = {t.strip() for t in (r["DirectEvidence"] or "").split("|") if t.strip()}
        if "marker/mechanism" not in tags:
            continue
        did = (r["DiseaseID"] or "").strip()
        if did:
            dsets[r["compound_id"]].add(did)
            dis_rows[(r["compound_id"], did)].append(r)

shared_dis = dsets["C027"] & dsets["C043"]
for did in sorted(shared_dis, key=lambda d: dis_rows[("C027", d)][0]["DiseaseName"]):
    t = tree.get(did, {})
    cat = "/".join(x for x in [("F03 정신질환" if t.get("is_F03_mental") == "1" else ""),
                               ("C10 신경계" if t.get("is_C10_nervous") == "1" else "")] if x)
    for cid, nm in PAIR:
        for r in dis_rows[(cid, did)]:
            rows.append({
                "node_type": "disease",
                "node_id": did,
                "node_name": r["DiseaseName"],
                "compound": nm,
                "compound_id_internal": cid,
                "compound_identifier": f"PubChem CID:{cov[cid]['cid']}",
                "species": "(CTD direct evidence, species not stated)",
                "relation_type": r["DirectEvidence"],
                "evidence_text": "",
                "nested_statement": 0,
                "pmids": r["PubMedIDs"],
                "pmid_urls": " ".join(PM + p for p in (r["PubMedIDs"] or "").split("|") if p),
                "source_db": "CTD",
                "source_record": f"MESH:{mesh.get(cid,'')}",
                "source_url": f"https://ctdbase.org/detail.go?type=disease&acc={did.split(':')[-1]}",
                "is_hub_node": int(did in hub),
                "mesh_tree": cat or "(neither F03 nor C10)",
                "retrieved_at": TODAY,
            })

# ---- 3. 공통 유전자에 걸린 변이 (ClinPGx) ---------------------------------------
pgx_gene = {g["gene_symbol"]: g for g in read(COV / "clinpgx_genes.csv")}
sym_of = {}
for (cid, gid), rr in gene_rows.items():
    sym_of[gid] = rr[0]["GeneSymbol"]
shared_syms = {sym_of[g] for g in shared_genes}
for a in read(COV / "clinpgx_annotations.csv"):
    if a["compound_id"] not in IDS or a["annotation_id"] in ("0", "FAIL", ""):
        continue
    syms = [s for s in (a["gene_symbols"] or "").split(";") if s]
    if not any(s in shared_syms for s in syms):
        continue
    g = pgx_gene.get(syms[0], {})
    rows.append({
        "node_type": "variant",
        "node_id": a["rsid"] or a["variant"],
        "node_name": f"{';'.join(syms)}  {a['variant']}",
        "compound": NAME[a["compound_id"]],
        "compound_id_internal": a["compound_id"],
        "compound_identifier": f"ClinPGx:{a['clinpgx_id']}",
        "species": "Homo sapiens",
        "relation_type": f"clinical annotation, level of evidence {a['level']}",
        "evidence_text": a["allele_phenotypes"],
        "nested_statement": 0,
        "pmids": "",
        "pmid_urls": "",
        "source_db": "ClinPGx",
        "source_record": a["annotation_id"],
        "source_url": f"https://www.clinpgx.org/clinicalAnnotation/{a['annotation_id']}",
        "is_hub_node": "",
        # 두 DB 를 이은 값. 이름이 아니라 NCBI GeneID 다.
        "mesh_tree": f"linked to CTD via NCBI GeneID:{g.get('ncbi_gene_id','?')}",
        "retrieved_at": TODAY,
    })

with io.open(EXP / "table_final_evidence.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)

byt = collections.Counter(r["node_type"] for r in rows)
print(f"최종 근거표 {len(rows)}행 — {dict(byt)}")
print(f"  공통 유전자 {len(shared_genes)}개 · 공통 질환 {len(shared_dis)}개 "
      f"(허브 {sum(1 for d in shared_dis if d in hub)}개 포함)")
nest = sum(1 for r in rows if r["nested_statement"])
print(f"  중첩 문장 행 {nest}개 — 원문을 그대로 실어 독자가 주어를 확인할 수 있게 했다")
pm = {p for r in rows for p in (r["pmids"] or "").split("|") if p}
print(f"  인용된 논문 {len(pm)}편 (PMID 중복 제거)")
print(f"\n기록: {EXP / 'table_final_evidence.csv'}")
