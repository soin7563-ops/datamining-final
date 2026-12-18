"""3단계 — 커버리지 교차표와 그림을 만든다.

입력
  data/coverage/coverage_raw.csv   API 기반 DB 7종 조회 결과
  data/coverage/ctd_summary.csv    CTD 집계 (역검증 통과분만)
  data/incb_compounds.csv          마스터 목록

출력
  experiment/table_coverage.csv            물질 320종 x DB 9종 교차표
  experiment/fig_coverage_by_db.png        DB별 기록 보유 물질 수
  experiment/fig_coverage_distribution.png 물질이 몇 개 DB에 걸리는지 분포
  experiment/fig_coverage_matrix.png       상위 물질의 DB 보유 여부 행렬

라벨 규칙 (4주차 교안)
  정수/ID  기록 있음      0  조회했으나 기록 없음
  ID?      식별자 미해결  FAIL  요청 실패
  '기록 없음'과 '조회 실패'를 같은 칸에 넣지 않는다.

그림 규칙
  한 계열이면 한 색(파랑). 명목 범주에 값 램프를 입히지 않는다.
  연속 크기는 한 색조 light->dark. 격자·축은 실선 헤어라인.
  보고서가 영문이므로 그림 라벨도 영문으로 쓴다.
"""
import pathlib
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = pathlib.Path(__file__).resolve().parents[1]
COV, EXP = ROOT / "data" / "coverage", ROOT / "experiment"

# 검증된 기본 팔레트 (dataviz reference palette, light surface #ffffff)
BLUE, INK, INK2 = "#257de0", "#191919", "#666666"
GRID, AXIS, EMPTY = "#e7e7e7", "#c2c2c2", "#f2f2f2"
SEQ = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Segoe UI", "DejaVu Sans", "Arial"],
    "axes.edgecolor": AXIS, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2,
    "text.color": INK, "axes.titlecolor": INK,
    "figure.facecolor": "white", "axes.facecolor": "white",
    "axes.spines.top": False, "axes.spines.right": False,
})

# 표시 이름 -> coverage_raw.csv 의 열 이름
DBS = [
    ("PubChem BioAssay", "pubchem_aids_total"),
    ("ChEMBL",           "chembl_id"),
    ("DrugBank",         "drugbank_id"),
    ("ClinicalTrials",   "clinicaltrials_n"),
    # KEGG 는 COMPOUND(C번호)와 DRUG(D번호)를 따로 둔다. 합치지 않는다.
    # COMPOUND 는 대사경로 연결, DRUG 는 표적·대사효소 주석이라 근거의 성격이 다르다.
    ("KEGG COMPOUND",    "kegg_cpd_id"),
    ("KEGG DRUG",        "kegg_drug_id"),
    ("iLINCS",           "ilincs_n"),
    ("ClinPGx",          "clinpgx_id"),
    ("CTD gene",         "ctd_genes_human"),
    ("CTD disease",      "ctd_disease_direct"),
]
BAD = {"", "0", "0.0", "nan", "none", "false", "id?", "fail"}


def has_data(v):
    """기록이 있으면 True. 0 / ID? / FAIL / 빈값은 False."""
    s = str(v).strip().lower()
    if s in BAD:
        return False
    try:
        return float(s) > 0
    except ValueError:
        return True          # ID 문자열 (CHEMBL70, D00842, PA450550 …)


def status(v):
    """칸의 성격을 4가지로 나눈다 (교안 라벨 체계)."""
    s = str(v).strip().lower()
    if s in ("id?",):
        return "ID?"
    if s in ("fail",):
        return "FAIL"
    if s in ("", "nan", "none"):
        return "missing"
    return "data" if has_data(v) else "zero"


# ---- 자료 합치기 -----------------------------------------------------------------
master = pd.read_csv(ROOT / "data" / "incb_compounds.csv", dtype=str)
cov = pd.read_csv(COV / "coverage_raw.csv", dtype=str)
ctd = pd.read_csv(COV / "ctd_summary.csv", dtype=str)

print(f"마스터 {len(master)}종 | API 스크린 {len(cov)}종 | CTD 집계 {len(ctd)}종")
missing = set(master["compound_id"]) - set(cov["compound_id"])
if missing:
    print(f"  [주의] API 스크린에 빠진 물질 {len(missing)}종: {sorted(missing)[:8]} …")

t = (master[["compound_id", "name_inn", "lists", "schedules", "cid",
             "flag_unresolved_structure", "mixture_name_in_source"]]
     .merge(cov.drop(columns=["name_inn", "cid"], errors="ignore"),
            on="compound_id", how="left")
     .merge(ctd[["compound_id", "ctd_mesh_id", "match_method", "verdict",
                 "ctd_gene_rows", "ctd_genes_unique", "ctd_genes_human",
                 "ctd_disease_rows", "ctd_disease_direct"]],
            on="compound_id", how="left"))

for label, col in DBS:
    t[f"has__{label}"] = t[col].map(has_data) if col in t.columns else False
    t[f"st__{label}"] = t[col].map(status) if col in t.columns else "missing"

names = [lab for lab, _ in DBS]
t["n_dbs_with_data"] = t[[f"has__{n}" for n in names]].sum(axis=1)
t["n_failed_queries"] = (t[[f"st__{n}" for n in names]] == "FAIL").sum(axis=1)

t = t.sort_values(["n_dbs_with_data", "name_inn"], ascending=[False, True])
t.to_csv(EXP / "table_coverage.csv", index=False, encoding="utf-8-sig")
print(f"\n저장: {EXP/'table_coverage.csv'}  {len(t)}행")

# ---- 요약 수치 --------------------------------------------------------------------
counts = {lab: int(t[f"has__{lab}"].sum()) for lab in names}
print("\nDB별 기록 보유 물질 수 (320종 기준)")
for lab in names:
    fails = int((t[f"st__{lab}"] == "FAIL").sum())
    flag = f"   [조회 실패 {fails}건]" if fails else ""
    print(f"  {lab:<18} {counts[lab]:>4}  ({counts[lab]/len(t)*100:4.1f}%){flag}")

dist = t["n_dbs_with_data"].value_counts().sort_index()
print("\n물질이 걸린 DB 수의 분포")
for k, v in dist.items():
    print(f"  {k}개 DB: {v:>4}종")
print(f"\n  어느 DB에도 기록이 없는 물질: {int((t['n_dbs_with_data'] == 0).sum())}종")
print(f"  5개 이상 DB에 기록이 있는 물질: {int((t['n_dbs_with_data'] >= 5).sum())}종")

# ---- 그림 1: DB별 보유 물질 수 (가로 막대, 한 계열 = 한 색) --------------------------
fig, ax = plt.subplots(figsize=(8.2, 4.4), dpi=200)
order = sorted(names, key=lambda n: counts[n])
vals = [counts[n] for n in order]
ax.barh(order, vals, color=BLUE, height=0.62)
ax.set_xlim(0, len(t) * 1.06)
ax.xaxis.grid(True, color=GRID, linewidth=0.8)
ax.set_axisbelow(True)
ax.yaxis.grid(False)
for y, v in enumerate(vals):
    ax.text(v + len(t) * 0.012, y, f"{v}", va="center", ha="left",
            fontsize=9, color=INK)
ax.set_xlabel(f"Compounds with at least one record  (of {len(t)})", fontsize=9)
ax.set_title("Database coverage of INCB-controlled compounds", fontsize=11.5, pad=12)
ax.tick_params(length=0)
fig.tight_layout()
fig.savefig(EXP / "fig_coverage_by_db.png", bbox_inches="tight")
plt.close(fig)

# ---- 그림 2: 물질이 걸린 DB 수의 분포 -------------------------------------------------
fig, ax = plt.subplots(figsize=(7.4, 3.9), dpi=200)
xs = list(range(0, len(names) + 1))
ys = [int(dist.get(k, 0)) for k in xs]
ax.bar(xs, ys, color=BLUE, width=0.62)
ax.yaxis.grid(True, color=GRID, linewidth=0.8)
ax.set_axisbelow(True)
for x, y in zip(xs, ys):
    if y:
        ax.text(x, y + max(ys) * 0.02, str(y), ha="center", va="bottom",
                fontsize=8.5, color=INK)
ax.set_xticks(xs)
ax.set_xlabel("Number of databases holding a record", fontsize=9)
ax.set_ylabel("Compounds", fontsize=9)
ax.set_title("How many compounds are documented in how many databases",
             fontsize=11.5, pad=12)
ax.tick_params(length=0)
fig.tight_layout()
fig.savefig(EXP / "fig_coverage_distribution.png", bbox_inches="tight")
plt.close(fig)

# ---- 물질 계열 분류 -----------------------------------------------------------------
# 주의: 이름 패턴에 기댄 근사 분류다. 구조로 분류한 것이 아니므로
# 보고서에서 'heuristic' 임을 밝혀야 한다. 순서는 그림에 나타날 순서다.
FAMILIES = [
    ("Opioid (classical)",
     r"morphin|codein|thebain|oxycodone|oxymorphone|hydrocodone|hydromorphone|"
     r"heroin|methadone|buprenorphine|pethidine|pentazocine|levorphanol|"
     r"dextropropoxyphene|dextromoramide|dipipanone|phenazocine|piritramide|"
     r"tilidine|ketobemidone|desomorphine|metazocine|normethadone|acetylmethadol|"
     r"alphaprodine|bezitramide|etorphine|nicomorphine|thebacon|diphenoxylate"),
    ("Fentanyl analogue", r"fentanyl|fentanil"),
    ("Nitazene", r"nitazene|nitazine"),
    ("Benzodiazepine", r"azepam|azolam|zolam|diazep"),
    ("Barbiturate", r"barbital|barbitone|barbitol"),
    ("Z-drug / other sedative",
     r"zolpidem|zopiclone|zaleplon|methaqualone|glutethimide|meprobamate|"
     r"ethchlorvynol|chloral|hydroxybutiric|hydroxybutyric|carisoprodol"),
    ("Synthetic cannabinoid",
     r"inaca|inaka|pinaca|chminaca|fubinaca|jwh|akb|apinaca|pb-22|"
     r"cannabinol|cannabis|htcp|hhc"),
    ("Synthetic cathinone", r"cathinone|cathine|methcathin|pyrovalerone|pvp\b|mdpv|mephedrone"),
    ("Amphetamine / phenethylamine",
     r"amfetamine|amphetamine|mdma|nbome|2c-|dox|\bmda\b|\bpma\b|phentermine|"
     r"methylphenidate|aminorex|benzfetamine|mazindol|pemoline|fenetylline"),
    ("Tryptamine / other hallucinogen",
     r"tryptamine|psilocy|lysergide|\blsd\b|\bdmt\b|bufotenine|ibogaine|mescaline"),
    ("Arylcyclohexylamine", r"ketamine|phencyclidine|\bpcp\b|cyclidine|cyclohexyl"),
]


def family(name):
    s = str(name).lower()
    for lab, pat in FAMILIES:
        if re.search(pat, s):
            return lab
    return "Other / unclassified"


t["family"] = t["name_inn"].map(family)

# ---- 그림 3: 계열별 수록률 (계열 x DB) ------------------------------------------------
# 이전 판은 '가장 잘 기록된 40종'만 그려서 거의 전부 채워진 파란 벽이 되었다.
# 변이가 없는 구간만 보여 주는 그림이었으므로 폐기하고, 실제 신호인
# '계열에 따른 수록률 격차'를 그린다.
order = [lab for lab, _ in FAMILIES] + ["Other / unclassified"]
order = [f for f in order if (t.family == f).sum() > 0]
rate = (t.groupby("family")[[f"has__{n}" for n in names]].mean() * 100).reindex(order)
cnt = t.family.value_counts().reindex(order)

fig, ax = plt.subplots(figsize=(9.2, 5.4), dpi=200)
seq = LinearSegmentedColormap.from_list("seq", SEQ)
im = ax.imshow(rate.to_numpy(), cmap=seq, vmin=0, vmax=100, aspect="auto")
ax.set_xticks(range(len(names)))
ax.set_xticklabels(names, rotation=38, ha="right", fontsize=8.5)
ax.set_yticks(range(len(order)))
ax.set_yticklabels([f"{f}  (n={cnt[f]})" for f in order], fontsize=8.5)
ax.set_xticks(np.arange(-.5, len(names), 1), minor=True)
ax.set_yticks(np.arange(-.5, len(order), 1), minor=True)
ax.grid(which="minor", color="white", linewidth=1.8)
ax.tick_params(which="both", length=0)
for s in ax.spines.values():
    s.set_visible(False)
# 값은 칸 안에 직접 적는다. 색만으로 수를 읽게 하지 않는다.
for i in range(len(order)):
    for j in range(len(names)):
        v = rate.iat[i, j]
        ax.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=7.4,
                color="white" if v >= 55 else INK)
ax.set_title("Share of compounds with at least one record (%)\n"
             "by substance family — family labels are heuristic, from name patterns",
             fontsize=10.5, pad=12)
cb = fig.colorbar(im, ax=ax, fraction=0.022, pad=0.015)
cb.outline.set_visible(False)
cb.ax.tick_params(length=0, labelsize=8)
fig.tight_layout()
fig.savefig(EXP / "fig_coverage_by_family.png", bbox_inches="tight")
plt.close(fig)

# ---- 그림 4: 320종 전수 x DB 보유 행렬, 계열별로 묶어서 -------------------------------
t4 = t.sort_values(["family", "n_dbs_with_data", "name_inn"],
                   ascending=[True, False, True])
t4 = t4.set_index("family").loc[order].reset_index()
M = t4[[f"has__{n}" for n in names]].astype(int).to_numpy()
fig, ax = plt.subplots(figsize=(7.4, 11.0), dpi=200)
cmap = LinearSegmentedColormap.from_list("presence", [EMPTY, BLUE])
ax.imshow(M, cmap=cmap, vmin=0, vmax=1, aspect="auto", interpolation="nearest")
ax.set_xticks(range(len(names)))
ax.set_xticklabels(names, rotation=38, ha="right", fontsize=8.5)
# 320행에 이름을 다 붙이면 읽을 수 없다. 계열 경계에만 라벨을 둔다.
bounds, pos = [], []
start = 0
for f in order:
    n = int((t4.family == f).sum())
    if n:
        pos.append((start + n / 2 - 0.5, f"{f}  (n={n})"))
        start += n
        bounds.append(start - 0.5)
ax.set_yticks([p for p, _ in pos])
ax.set_yticklabels([l for _, l in pos], fontsize=8.2)
for b in bounds[:-1]:
    ax.axhline(b, color=AXIS, linewidth=1.0)
ax.set_xticks(np.arange(-.5, len(names), 1), minor=True)
ax.grid(which="minor", axis="x", color="white", linewidth=1.4)
ax.tick_params(which="both", length=0)
for s in ax.spines.values():
    s.set_visible(False)
ax.set_title("Every one of the 320 compounds, grouped by family\n"
             "filled = at least one record; empty = queried, none found",
             fontsize=10.5, pad=12)
fig.tight_layout()
fig.savefig(EXP / "fig_coverage_matrix.png", bbox_inches="tight")
plt.close(fig)

print("\n계열별 물질 수")
print(cnt.to_string())
print(f"\n그림 4장 저장: {EXP}")
print("\n기록이 가장 많은 15종")
cols = ["compound_id", "name_inn", "n_dbs_with_data", "pubchem_aids_total",
        "clinicaltrials_n", "ctd_genes_human", "ctd_disease_direct"]
print(t[cols].head(15).to_string(index=False))
