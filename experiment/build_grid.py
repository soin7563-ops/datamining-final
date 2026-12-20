"""4단계 — 오피오이드 × 진정제 격자 전수를 두 층위에서 계산한다.

사전 선언(experiment/selection_criteria.md)이 정한 것만 한다.
  축     experiment/grid_axes.csv  (73 × 61 = 4,453쌍, 전수)
  층위   유전자 층과 질환 층을 **따로** 센다. 합산하지 않는다.
  종     사람(Homo sapiens)만
  질환   DirectEvidence 에 marker/mechanism 이 있는 것만. therapeutic 은 분리
  식별   GeneID / DiseaseID. 이름으로 맞추지 않는다
  지표   원 개수와 Jaccard 를 함께 적는다
  허브   다빈도 상위 24개 질환을 뺀 뒤의 공통 노드도 함께 적는다

출력
  experiment/table_grid_pairs.csv     쌍 4,453개 전수
  experiment/table_grid_compounds.csv 축 물질 134종의 노드 수
  experiment/table_hub_diseases.csv   허브로 판정된 질환과 그 빈도
"""
import collections
import csv
import io
import pathlib
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = pathlib.Path(__file__).resolve().parents[1]
COV, EXP = ROOT / "data" / "coverage", ROOT / "experiment"
N_HUB = 24                      # 사전 선언한 값. 바꾸려면 선언문 변경 이력에 먼저 적는다
HUB_SENSITIVITY = (12, 24, 48)  # 민감도 확인용. 판정에는 N_HUB 만 쓴다


def read(path):
    with io.open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def jac(a, b):
    u = len(a | b)
    return round(len(a & b) / u, 4) if u else 0.0


# ---- 축 ----------------------------------------------------------------------
axes = read(EXP / "grid_axes.csv")
OPI = [a for a in axes if a["axis"] == "opioid"]
SED = [a for a in axes if a["axis"] == "sedative"]
name = {a["compound_id"]: a["name_inn"] for a in axes}
sub = {a["compound_id"]: a["subclass"] for a in axes}
AXIS_IDS = {a["compound_id"] for a in OPI + SED}
print(f"축: 오피오이드 {len(OPI)}종 × 진정제 {len(SED)}종 = {len(OPI)*len(SED):,}쌍")

# ---- 유전자 층 ----------------------------------------------------------------
# 사람 기록만 쓴다. CTD 기록의 83.7%가 생쥐·쥐 등이고, 섞으면 종이 뒤섞인 주장이 된다.
gene_set = collections.defaultdict(set)
gene_pmid = collections.defaultdict(set)       # (물질, 유전자) -> PMID 집합
gene_act = collections.defaultdict(set)        # (물질, 유전자) -> 작용 유형
# 근거 집중도와 중첩 문장을 세기 위한 보조 집계 (아래 '근거의 질' 참조)
pmid_nodes_g = collections.defaultdict(lambda: collections.defaultdict(set))
nested_rows = collections.Counter()
direct_rows = collections.Counter()
g_rows = n_human = 0
with io.open(COV / "ctd_chem_gene.csv", encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        g_rows += 1
        if r["Organism"] != "Homo sapiens":
            continue
        cid, gid = r["compound_id"], (r["GeneID"] or "").strip()
        if not gid or cid not in AXIS_IDS:
            continue
        n_human += 1
        gene_set[cid].add(gid)
        # CTD 는 '[...]' 로 제3의 물질 작용을 감싼 중첩 문장을 쓴다. 그런 행의 주어는
        # 우리 물질이 아닐 수 있다 (미다졸람이 CYP3A4 측정용 기질로 쓰인 행 등).
        (nested_rows if "[" in (r["Interaction"] or "") else direct_rows)[cid] += 1
        for p in (r["PubMedIDs"] or "").split("|"):
            if p.strip():
                gene_pmid[(cid, gid)].add(p.strip())
                pmid_nodes_g[cid][p.strip()].add(gid)
        for a in (r["InteractionActions"] or "").split("|"):
            if a.strip():
                gene_act[(cid, gid)].add(a.strip())
print(f"유전자 기록 {g_rows:,}행 → 축 물질의 사람 기록 {n_human:,}행")

gsym = {}
with io.open(COV / "ctd_chem_gene.csv", encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        gid = (r["GeneID"] or "").strip()
        if gid and gid not in gsym:
            gsym[gid] = r["GeneSymbol"]

# ---- 질환 층 ------------------------------------------------------------------
# DirectEvidence 는 'marker/mechanism', 'therapeutic', 또는 둘 다('marker/mechanism|therapeutic')
# 가 올 수 있다. 문자열 전체 비교로 'marker/mechanism' 만 보면 둘 다인 행을 놓친다.
dis_mm = collections.defaultdict(set)          # marker/mechanism
dis_tx = collections.defaultdict(set)          # therapeutic (분리 보고용)
dis_pmid = collections.defaultdict(set)
pmid_nodes_d = collections.defaultdict(lambda: collections.defaultdict(set))
dname = {}
d_rows = n_direct = 0
with io.open(COV / "ctd_chem_disease.csv", encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        d_rows += 1
        de = (r["DirectEvidence"] or "").strip()
        if not de:
            continue                            # 추론 근거는 직접근거가 아니다
        cid, did = r["compound_id"], (r["DiseaseID"] or "").strip()
        if not did or cid not in AXIS_IDS:
            continue
        n_direct += 1
        dname.setdefault(did, r["DiseaseName"])
        tags = {t.strip() for t in de.split("|")}
        if "marker/mechanism" in tags:
            dis_mm[cid].add(did)
            for p in (r["PubMedIDs"] or "").split("|"):
                if p.strip():
                    dis_pmid[(cid, did)].add(p.strip())
                    pmid_nodes_d[cid][p.strip()].add(did)
        if "therapeutic" in tags:
            dis_tx[cid].add(did)
print(f"질환 기록 {d_rows:,}행 → 축 물질의 직접근거 {n_direct:,}행")

# ---- 근거의 질 — 집중도 -------------------------------------------------------
# 쌍별 PMID 대조(C3)만으로는 '논문 한 편이 노드 수백 개를 만든 경우'를 못 잡는다.
# 페노바르비탈은 사람 유전자 1,225개 중 968개(79%)가 PMID 19159669 한 편에서 나온다.
# 마이크로어레이 한 번이다. 노드가 많다고 근거가 많은 것이 아니다.
def concentration(per_pmid):
    """노드를 가장 많이 만든 논문 한 편이 전체 노드의 몇 할을 덮는가."""
    if not per_pmid:
        return 0.0, 0, ""
    allnodes = set().union(*per_pmid.values())
    pm, s = max(per_pmid.items(), key=lambda kv: (len(kv[1]), kv[0]))
    return round(len(s) / len(allnodes), 4), len(per_pmid), pm


conc_g = {c: concentration(pmid_nodes_g.get(c, {})) for c in AXIS_IDS}
conc_d = {c: concentration(pmid_nodes_d.get(c, {})) for c in AXIS_IDS}
nested_frac = {}
for c in AXIS_IDS:
    tot = nested_rows[c] + direct_rows[c]
    nested_frac[c] = round(nested_rows[c] / tot, 4) if tot else 0.0
tn, td = sum(nested_rows.values()), sum(direct_rows.values())
print(f"\n중첩 문장('[...]'로 제3 물질 작용을 감쌈): {tn:,}행 / 전체 {tn+td:,}행 "
      f"({tn/(tn+td)*100:.1f}%)")
print("  이런 행은 주어가 우리 물질이 아닐 수 있다. 공통 노드를 셀 때 방향 확인이 필요하다.")

# ---- 허브 질환 ----------------------------------------------------------------
# '몇 종의 축 물질에서 나타나는가'로 센다. 행 수가 아니라 물질 수다.
freq = collections.Counter()
for cid, s in dis_mm.items():
    for did in s:
        freq[did] += 1
ranked = sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))
HUB = {did for did, _ in ranked[:N_HUB]}
with io.open(EXP / "table_hub_diseases.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["rank", "DiseaseID", "DiseaseName", "n_axis_compounds", "is_hub_at_24"])
    for i, (did, n) in enumerate(ranked, 1):
        w.writerow([i, did, dname.get(did, ""), n, int(did in HUB)])
print(f"\n허브 질환 상위 {N_HUB}개 (축 물질 {len(dis_mm)}종 기준):")
for i, (did, n) in enumerate(ranked[:N_HUB], 1):
    print(f"  {i:2d}. {n:3d}종  {dname.get(did,'')[:52]:<52} {did}")

# ---- 물질별 요약 --------------------------------------------------------------
with io.open(EXP / "table_grid_compounds.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["compound_id", "name_inn", "axis", "subclass",
                "n_genes_human", "n_disease_mm", "n_disease_tx",
                "gene_pmid_count", "gene_top_pmid", "gene_conc",
                "disease_pmid_count", "disease_top_pmid", "disease_conc",
                "nested_row_frac"])
    for a in OPI + SED:
        c = a["compound_id"]
        cg, cd = conc_g[c], conc_d[c]
        w.writerow([c, a["name_inn"], a["axis"], a["subclass"],
                    len(gene_set.get(c, ())), len(dis_mm.get(c, ())), len(dis_tx.get(c, ())),
                    cg[1], cg[2], cg[0], cd[1], cd[2], cd[0], nested_frac[c]])

# ---- 쌍 전수 ------------------------------------------------------------------
PK_PREFIX = ("CYP", "UGT", "SULT", "NAT", "GST", "FMO", "CES", "ABC", "SLCO", "SLC22")
PK_EXACT = {"POR", "ALDH2", "ADH1B", "ADH1C", "EPHX1", "NQO1"}
#   `HTR` 은 세로토닌 수용체 접두사지만 HTRA1(세린 단백질분해효소)도 함께
#   잡는다. 수용체가 아닌 유전자가 약력학으로 분류되면 C4 관문을 잘못 통과시킬
#   수 있으므로 번호까지 붙여 고정한다. 같은 종류의 약어 충돌로 이 저장소는
#   이미 두 번 손해를 봤다 (거짓 유전자 17,489행, 그리고 수용체 집계의 HTRA1).
#   사후 점검 결과 격자의 공통 유전자 36개 중 HTRA* 는 하나도 없어 이 충돌이
#   실제로 발동한 적은 없다. 결과는 바뀌지 않는다. 그래도 고쳐 둔다.
PD_PREFIX = ("OPR", "GABR", "GABBR", "DRD", "ADRA", "ADRB", "CHRM", "CHRNA",
             "CHRNB", "GRIN", "GRIA", "GRM", "SCN", "CACNA", "KCN", "SLC6A",
             "SLC18A") + tuple(f"HTR{i}" for i in range(1, 8))
PD_EXACT = {"TAAR1", "SIGMAR1", "CNR1", "CNR2"}


def pdpk(symbol):
    """공통 유전자를 약동학적 경쟁 / 약력학적 수렴으로 나눈다.

    접두사로 나누는 것이 여기서는 허용된다. 유전자 기호는 HGNC 가 계열별로
    체계적으로 붙이기 때문이다 (CYP3A4, GABRA1). 물질 이름과는 성격이 다르다.
    그래도 분류 결과는 파일로 남겨 눈으로 확인한다.
    배출펌프 ABCB1 은 약동학, 신경전달물질 수송체 SLC6A3 은 약력학이다.
    """
    s = (symbol or "").upper()
    if s in PD_EXACT or s.startswith(PD_PREFIX):
        return "pharmacodynamic"
    if s in PK_EXACT or s.startswith(PK_PREFIX):
        return "pharmacokinetic"
    return "other"


def pmid_independence(pm_a, pm_b):
    """양쪽 근거가 같은 논문 하나에서 나왔는지 본다 (14주차 교안).

    같은 PMID 를 두 DB 가 인용한 것은 근거 두 개가 아니다. 여기서는 한 걸음 더 나아가,
    물질 A 의 근거와 물질 B 의 근거가 같은 논문이면 '독립 근거 2건'이 아니라고 본다.
    """
    if not pm_a or not pm_b:
        return "no_pmid"
    only_a, only_b = pm_a - pm_b, pm_b - pm_a
    if only_a and only_b:
        return "independent"
    if only_a or only_b:
        return "partly_independent"
    return "single_source"


rows = []
pd_pk_seen = collections.Counter()
for oa in OPI:
    a = oa["compound_id"]
    ga, da = gene_set.get(a, set()), dis_mm.get(a, set())
    for sb in SED:
        b = sb["compound_id"]
        gb, db = gene_set.get(b, set()), dis_mm.get(b, set())
        sg, sd = ga & gb, da & db
        sd_nh = sd - HUB

        # 공통 유전자의 작용 유형과 독립성
        kinds, indep_g = set(), []
        for gid in sg:
            k = pdpk(gsym.get(gid, ""))
            kinds.add(k)
            pd_pk_seen[(gsym.get(gid, gid), k)] += 1
            indep_g.append(pmid_independence(gene_pmid.get((a, gid), set()),
                                             gene_pmid.get((b, gid), set())))
        # 공통 질환(허브 제외)의 독립성
        indep_d = [pmid_independence(dis_pmid.get((a, did), set()),
                                     dis_pmid.get((b, did), set())) for did in sd_nh]
        ok = {"independent", "partly_independent"}

        rows.append({
            "opioid_id": a, "opioid": oa["name_inn"], "opioid_subclass": oa["subclass"],
            "sedative_id": b, "sedative": sb["name_inn"], "sedative_subclass": sb["subclass"],
            "genes_a": len(ga), "genes_b": len(gb),
            "shared_genes": len(sg), "jaccard_gene": jac(ga, gb),
            "disease_a": len(da), "disease_b": len(db),
            "shared_disease": len(sd), "jaccard_disease": jac(da, db),
            "shared_disease_nonhub": len(sd_nh),
            "n_indep_gene": sum(1 for v in indep_g if v in ok),
            "n_indep_disease_nonhub": sum(1 for v in indep_d if v in ok),
            # 집중도는 쌍의 '약한 쪽'이 아니라 '심한 쪽'을 본다. 한쪽이 논문 한 편이면
            # 그 쌍의 겹침은 그 한 편에 매달려 있다.
            "max_gene_conc": max(conc_g[a][0], conc_g[b][0]),
            "max_disease_conc": max(conc_d[a][0], conc_d[b][0]),
            "mechanism_kinds": "|".join(sorted(k for k in kinds if k != "other")),
            "shared_gene_symbols": ";".join(sorted(gsym.get(g, g) for g in sg)),
            "shared_disease_nonhub_ids": ";".join(sorted(sd_nh)),
        })

fields = list(rows[0].keys())
with io.open(EXP / "table_grid_pairs.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    w.writerows(rows)
print(f"\n기록: table_grid_pairs.csv  {len(rows):,}쌍")

# ---- 층위 비교 — 이 과제의 중심 결과 -------------------------------------------
ng = sum(1 for r in rows if r["shared_genes"] > 0)
nd = sum(1 for r in rows if r["shared_disease"] > 0)
nb = sum(1 for r in rows if r["shared_genes"] > 0 and r["shared_disease"] > 0)
print(f"\n=== 층위별 '공통 노드가 1개라도 있는 쌍' ===")
print(f"  유전자 층  {ng:>5,}쌍 ({ng/len(rows)*100:5.1f}%)")
print(f"  질환   층  {nd:>5,}쌍 ({nd/len(rows)*100:5.1f}%)")
print(f"  양쪽 모두  {nb:>5,}쌍 ({nb/len(rows)*100:5.1f}%)")
print(f"  어느 층에도 없음  {len(rows)-ng-nd+nb:>5,}쌍")

print(f"\n=== 허브 제거 민감도 ===")
for k in HUB_SENSITIVITY:
    h = {d for d, _ in ranked[:k]}
    n = sum(1 for r in rows
            if len((dis_mm.get(r["opioid_id"], set()) & dis_mm.get(r["sedative_id"], set())) - h) > 0)
    mark = "  <- 사전 선언값" if k == N_HUB else ""
    print(f"  상위 {k:2d}개 제거 → 공통 질환이 남는 쌍 {n:,}쌍{mark}")

print(f"\n=== 공통 유전자의 작용 유형 분류 결과 (눈으로 확인할 것) ===")
byk = collections.defaultdict(list)
for (symb, k), n in pd_pk_seen.items():
    byk[k].append((n, symb))
for k in ("pharmacodynamic", "pharmacokinetic", "other"):
    v = sorted(byk.get(k, []), reverse=True)
    print(f"  {k} ({len(v)}종): " + ", ".join(f"{s}({n})" for n, s in v[:18]))
