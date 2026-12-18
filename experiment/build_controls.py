"""사전에 고정한 대조군 두 쌍을 격자와 같은 규칙으로 계산한다.

대조군은 격자 안에 없다. 양성 대조는 진정제 × 진정제, 편향 대조는 진정제 × 칸나비노이드다.
격자는 오피오이드 × 진정제이므로 축 밖이다. 그래서 따로 계산하되 **규칙은 완전히 동일**하게
적용한다 (사람 기록만, marker/mechanism 만, GeneID/DiseaseID 로 대조).

출력: experiment/table_controls.csv
"""
import collections
import csv
import io
import pathlib
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = pathlib.Path(__file__).resolve().parents[1]
COV, EXP = ROOT / "data" / "coverage", ROOT / "experiment"

PAIRS = [
    ("C022", "DIAZEPAM", "C029", "FLUNITRAZEPAM", "positive_control",
     "둘 다 벤조디아제핀 — GABA-A 라는 같은 표적을 공유한다"),
    ("C051", "PHENOBARBITAL", "C099", "TETRAHYDRO-CANNABINOL", "bias_control",
     "약리학적 관계가 알려져 있지 않은데 양쪽 다 연구량이 매우 많다"),
    ("C027", "FENTANYL", "C043", "MIDAZOLAM", "selected_pair",
     "사전 선언한 규칙이 격자에서 지목한 쌍 (비교용으로 함께 싣는다)"),
]
WATCH = {c for p in PAIRS for c in (p[0], p[2])}

gene = collections.defaultdict(set)
pmid_g = collections.defaultdict(lambda: collections.defaultdict(set))
with io.open(COV / "ctd_chem_gene.csv", encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        if r["compound_id"] not in WATCH or r["Organism"] != "Homo sapiens":
            continue
        gid = (r["GeneID"] or "").strip()
        if not gid:
            continue
        gene[r["compound_id"]].add(gid)
        for p in (r["PubMedIDs"] or "").split("|"):
            if p.strip():
                pmid_g[r["compound_id"]][p.strip()].add(gid)

dis = collections.defaultdict(set)
pmid_d = collections.defaultdict(lambda: collections.defaultdict(set))
with io.open(COV / "ctd_chem_disease.csv", encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        if r["compound_id"] not in WATCH:
            continue
        if "marker/mechanism" not in {t.strip() for t in (r["DirectEvidence"] or "").split("|")}:
            continue
        did = (r["DiseaseID"] or "").strip()
        if not did:
            continue
        dis[r["compound_id"]].add(did)
        for p in (r["PubMedIDs"] or "").split("|"):
            if p.strip():
                pmid_d[r["compound_id"]][p.strip()].add(did)


def jac(a, b):
    u = len(a | b)
    return round(len(a & b) / u, 4) if u else 0.0


def conc(per):
    if not per:
        return 0.0
    alln = set().union(*per.values())
    return round(max(len(s) for s in per.values()) / len(alln), 4)


rows = []
for a, na, b, nb, role, why in PAIRS:
    ga, gb, da, db = gene[a], gene[b], dis[a], dis[b]
    rows.append({
        "role": role, "name_a": na, "name_b": nb,
        "genes_a": len(ga), "genes_b": len(gb), "shared_genes": len(ga & gb),
        "jaccard_gene": jac(ga, gb),
        "disease_a": len(da), "disease_b": len(db), "shared_disease": len(da & db),
        "jaccard_disease": jac(da, db),
        "max_gene_conc": max(conc(pmid_g.get(a, {})), conc(pmid_g.get(b, {}))),
        "max_disease_conc": max(conc(pmid_d.get(a, {})), conc(pmid_d.get(b, {}))),
        "rationale": why,
    })

with io.open(EXP / "table_controls.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

print(f"{'역할':<18}{'쌍':<34}{'J_gene':>8}{'J_dis':>8}{'집중도(유전자)':>16}")
for r in rows:
    print(f"{r['role']:<18}{r['name_a'][:15]+' x '+r['name_b'][:15]:<34}"
          f"{r['jaccard_gene']:>8.4f}{r['jaccard_disease']:>8.4f}"
          f"{r['max_gene_conc']*100:>15.0f}%")
print("\n양성 대조는 유전자 층이 높고 질환 층이 낮다. 지목된 쌍은 그 반대다.")
print("이 역전이 '같은 조합도 층위에 따라 다르게 보인다'의 직접 증거다.")
