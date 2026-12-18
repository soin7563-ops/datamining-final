"""CTD 일괄 리포트에서 우리 물질 320종에 해당하는 행만 추출한다.

왜 일괄 파일인가
  CTD의 동적 조회 페이지(batchQuery.go)는 302를 돌려주어 프로그램 접근이 막혀 있다.
  정적 일괄 리포트는 받을 수 있으므로, 받아서 로컬에서 거른다.
  저장소에는 거른 부분집합만 넣는다 (DB 전체를 올리지 않는다).

매칭 규칙 (이름 유사도로 잇지 않는다)
  1순위  InChIKey   -> CTD ChemicalID   구조 기반, 가장 안전
  2순위  PubChem CID -> CTD ChemicalID
  3순위  CAS 번호    -> CTD ChemicalID
  4순위  정규화한 이름이 CTD의 ChemicalName 또는 동의어와 '완전히' 일치할 때만
  모두 실패하면 unmatched 로 남기고 사유를 기록한다.

주의: 같은 DB 안에서도 ID 표기가 다르다.
  CTD_chemicals.tsv.gz     ChemicalID = 'MESH:D009020'
  CTD_chem_gene_ixns.tsv.gz ChemicalID = 'D009020'
  접두사를 떼고 맞춰야 한다. 떼지 않으면 320종 전부가 불일치한다(실제로 겪음).

출력
  ctd_chemical_map.csv    우리 물질 -> MeSH ID 매핑과 그 근거
  ctd_chem_gene.csv       물질->유전자 상호작용 (근거표의 원재료)
  ctd_chem_disease.csv    물질->질환 연관 (직접근거/추론 구분)
  ctd_summary.csv         물질별 집계

인용 의무: CTD 데이터를 쓰는 모든 간행물은 CTD를 인용해야 한다.
  http://ctdbase.org/about/legal.jsp
"""
import csv, gzip, pathlib, re, sys
from collections import defaultdict

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = pathlib.Path(__file__).resolve().parents[2]
CACHE, OUT = ROOT / ".cache" / "ctd", ROOT / "data" / "coverage"


def norm(s):
    return re.sub(r"[^a-z0-9]", "", str(s).lower())


def rows(path):
    """CTD 리포트는 '#'로 시작하는 머리말 뒤에 '# Fields:' 다음 줄이 열 이름이다."""
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as f:
        header, in_fields = None, False
        for line in f:
            if line.startswith("#"):
                t = line.lstrip("#").strip()
                if in_fields and t:
                    header = [c.strip() for c in t.split("\t")]
                    in_fields = False
                elif t.lower().startswith("fields"):
                    in_fields = True
                continue
            if header is None:
                continue
            yield dict(zip(header, line.rstrip("\n").split("\t")))


# ---- 1. CTD 물질 사전 --------------------------------------------------------
print("1) CTD_chemicals.tsv.gz 읽는 중 …")
by_ikey, by_cid, by_cas, by_name = {}, {}, {}, {}
n = 0
for r in rows(CACHE / "CTD_chemicals.tsv.gz"):
    n += 1
    mid = (r.get("ChemicalID") or "").strip()
    if not mid:
        continue
    mid = mid.split(":", 1)[-1]          # 'MESH:D009020' -> 'D009020'
    if (r.get("InChIKey") or "").strip():
        by_ikey.setdefault(r["InChIKey"].strip(), mid)
    if (r.get("PubChemCID") or "").strip():
        for c in r["PubChemCID"].split("|"):
            if c.strip():
                by_cid.setdefault(c.strip(), mid)
    for c in (r.get("CasRN") or "").split("|"):
        if c.strip():
            by_cas.setdefault(c.strip(), mid)
    by_name.setdefault(norm(r.get("ChemicalName")), mid)
    for col in ("MESHSynonyms", "CTDCuratedSynonyms"):
        for s in (r.get(col) or "").split("|"):
            if s.strip():
                by_name.setdefault(norm(s), mid)
print(f"   물질 {n:,}건 | InChIKey {len(by_ikey):,} | CID {len(by_cid):,} | "
      f"CAS {len(by_cas):,} | 이름 {len(by_name):,}")

# ---- 2. 우리 물질 매핑 --------------------------------------------------------
comp = pd.read_csv(ROOT / "data" / "incb_compounds.csv", dtype=str)
try:
    names = pd.read_csv(OUT / "pubchem_names.csv", dtype=str).set_index("compound_id")
except FileNotFoundError:
    names = None

mapping, mesh2cmp = [], defaultdict(list)
for _, r in comp.iterrows():
    cid_, mid, how = r["compound_id"], None, "unmatched"
    val = lambda k: ("" if pd.isna(r.get(k)) else str(r.get(k)).strip())
    ikey, pcid, cas = val("inchikey"), val("cid"), val("cas_incb")

    if ikey and ikey in by_ikey:
        mid, how = by_ikey[ikey], "inchikey"
    elif pcid and pcid in by_cid:
        mid, how = by_cid[pcid], "pubchem_cid"
    elif cas and cas in by_cas:
        mid, how = by_cas[cas], "cas"
    else:
        cands = [r["name_inn"]]
        if names is not None and cid_ in names.index:
            cands.append(names.loc[cid_, "pubchem_title"])
        for c in cands:
            k = norm(c)
            if k and k in by_name:
                mid, how = by_name[k], "name_exact"
                break
    if mid:
        mesh2cmp[mid].append(cid_)
    mapping.append({"compound_id": cid_, "name_inn": r["name_inn"],
                    "inchikey": ikey, "cid": pcid, "cas_incb": cas,
                    "ctd_mesh_id": mid or "", "match_method": how})

mp = pd.DataFrame(mapping)
mp.to_csv(OUT / "ctd_chemical_map.csv", index=False, encoding="utf-8-sig")
print("\n2) 매핑 결과:", mp["match_method"].value_counts().to_dict())
print(f"   CTD에서 찾은 물질 {mp['ctd_mesh_id'].ne('').sum()} / {len(mp)}")

# 역검증 결과가 있으면 통과한 것만 쓴다 (verify_ctd_map.py 참고).
# 없으면 전부 쓰되 경고한다 — 약어 충돌로 거짓 연결이 섞인다.
vpath = OUT / "ctd_chemical_map_verified.csv"
if vpath.exists():
    v = pd.read_csv(vpath, dtype=str).fillna("")
    allow = set(v.loc[v["use"].str.lower() == "true", "compound_id"])
    dropped = {c for c in mesh2cmp for c in mesh2cmp[c]} if False else None
    mesh2cmp = {m: [c for c in cs if c in allow] for m, cs in mesh2cmp.items()}
    mesh2cmp = defaultdict(list, {m: cs for m, cs in mesh2cmp.items() if cs})
    print(f"   역검증 적용: 통과한 {len(allow)}종만 사용 "
          f"(제외 {len(v) - len(allow)}종 = 미발견·약어충돌·구조불일치)")
else:
    print("   [경고] 역검증 파일이 없습니다. verify_ctd_map.py 를 먼저 돌리세요.")

keep = set(mesh2cmp)

# ---- 3. 물질 -> 유전자 --------------------------------------------------------
print("\n3) CTD_chem_gene_ixns.tsv.gz 거르는 중 …")
cols = ["compound_id", "ctd_mesh_id", "ChemicalName", "GeneSymbol", "GeneID",
        "Organism", "OrganismID", "Interaction", "InteractionActions", "PubMedIDs"]
kept = scanned = 0
with open(OUT / "ctd_chem_gene.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    for r in rows(CACHE / "CTD_chem_gene_ixns.tsv.gz"):
        scanned += 1
        mid = r.get("ChemicalID")
        if mid in keep:
            for cid_ in mesh2cmp[mid]:
                w.writerow({"compound_id": cid_, "ctd_mesh_id": mid,
                            **{k: r.get(k, "") for k in cols[2:]}})
                kept += 1
        if scanned % 2_000_000 == 0:
            print(f"   {scanned:,}행 검사, {kept:,}행 보관")
print(f"   완료: {scanned:,}행 중 {kept:,}행 보관")

# ---- 4. 물질 -> 질환 ----------------------------------------------------------
print("\n4) CTD_chemicals_diseases.tsv.gz 거르는 중 …")
dcols = ["compound_id", "ctd_mesh_id", "ChemicalName", "DiseaseName", "DiseaseID",
         "DirectEvidence", "InferenceGeneSymbol", "InferenceScore", "PubMedIDs"]
dkept = dscanned = ddirect = 0
with open(OUT / "ctd_chem_disease.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=dcols)
    w.writeheader()
    for r in rows(CACHE / "CTD_chemicals_diseases.tsv.gz"):
        dscanned += 1
        mid = r.get("ChemicalID")
        if mid in keep:
            for cid_ in mesh2cmp[mid]:
                w.writerow({"compound_id": cid_, "ctd_mesh_id": mid,
                            **{k: r.get(k, "") for k in dcols[2:]}})
                dkept += 1
                if (r.get("DirectEvidence") or "").strip():
                    ddirect += 1
        if dscanned % 5_000_000 == 0:
            print(f"   {dscanned:,}행 검사, {dkept:,}행 보관")
print(f"   완료: {dscanned:,}행 중 {dkept:,}행 보관 (직접근거 {ddirect:,}행)")

# ---- 5. 물질별 집계 ------------------------------------------------------------
g = pd.read_csv(OUT / "ctd_chem_gene.csv", dtype=str)
d = pd.read_csv(OUT / "ctd_chem_disease.csv", dtype=str)
d["_direct"] = d["DirectEvidence"].fillna("").str.strip().ne("")

s = mp[["compound_id", "name_inn", "ctd_mesh_id", "match_method"]].copy()
if vpath.exists():
    s = s.merge(v[["compound_id", "verdict", "ctd_name"]], on="compound_id", how="left")
    s.loc[~s["compound_id"].isin(allow), "ctd_mesh_id"] = ""   # 쓰지 않는 연결은 비움
s["ctd_gene_rows"] = s["compound_id"].map(g.groupby("compound_id").size()).fillna(0).astype(int)
s["ctd_genes_unique"] = s["compound_id"].map(
    g.groupby("compound_id")["GeneID"].nunique()).fillna(0).astype(int)
s["ctd_genes_human"] = s["compound_id"].map(
    g[g["Organism"] == "Homo sapiens"].groupby("compound_id")["GeneID"].nunique()
).fillna(0).astype(int)
s["ctd_disease_rows"] = s["compound_id"].map(d.groupby("compound_id").size()).fillna(0).astype(int)
s["ctd_disease_direct"] = s["compound_id"].map(
    d[d["_direct"]].groupby("compound_id").size()).fillna(0).astype(int)
s.to_csv(OUT / "ctd_summary.csv", index=False, encoding="utf-8-sig")

print("\n5) 집계")
print(f"   CTD 유전자 기록이 있는 물질: {(s['ctd_gene_rows'] > 0).sum()} / {len(s)}")
print(f"   사람 유전자 기록이 있는 물질: {(s['ctd_genes_human'] > 0).sum()} / {len(s)}")
print(f"   질환 직접근거가 있는 물질:   {(s['ctd_disease_direct'] > 0).sum()} / {len(s)}")
print("\n   사람 유전자 수 상위 15종:")
for _, r in s.nlargest(15, "ctd_genes_human").iterrows():
    print(f"     {r['compound_id']}  {str(r['name_inn'])[:34]:<34} "
          f"유전자 {r['ctd_genes_human']:>4}  질환직접근거 {r['ctd_disease_direct']:>4}")
