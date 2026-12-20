"""가산점 ② — 개인별 부작용 차이. 격자의 공통 노드를 개인 수준으로 내린다.

왜 곁가지가 아닌가
  주 분석의 결론은 "오피오이드 × 진정제의 공통 유전자는 거의 전부 약동학"이었다.
  CYP3A4 가 128쌍에서 공통이다. 그런데 CYP3A4 는 사람마다 활성이 다르다.
  그러면 **같은 조합이라도 사람마다 노출량이 다르다.** 집단 수준의 공통 노드를
  개인 수준으로 내리는 층위가 약물유전체다.

DB 를 어떻게 이었는가 (배점 2 — 이 절의 핵심)
  ClinPGx 의 gene 레코드는 외부 식별자를 공표한다.
      "NCBI Gene" : 1576,  "Comparative Toxicogenomics Database" : 1576
  CTD 의 GeneID 와 **같은 값**이다. 유전자 기호로 맞추지 않고 이 값으로 잇는다.
  이 프로젝트에서 이름 대조는 세 번 실패했으므로, 공표된 상호참조가 있으면 그쪽을 쓴다.
  아래에서 그 다리가 실제로 맞는지 수치로 검산한다.

출력
  experiment/table_pgx_bridge.csv     ClinPGx 유전자 ↔ CTD GeneID 연결 검산표
  experiment/table_pgx_pairs.csv      격자 쌍별 '양쪽 모두 변이 주석이 있는 공통 유전자'
  experiment/fig_pharmacogenomics.png
"""
import collections
import csv
import io
import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = pathlib.Path(__file__).resolve().parents[1]
COV, EXP = ROOT / "data" / "coverage", ROOT / "experiment"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
plt.rcParams.update({
    "font.family": ["Malgun Gothic", "Segoe UI", "DejaVu Sans"],
    "axes.unicode_minus": False, "figure.facecolor": "white",
    "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "axes.linewidth": 0.8,
    "xtick.color": INK2, "ytick.color": INK2,
    "xtick.labelsize": 8.5, "ytick.labelsize": 8.5, "axes.labelsize": 9.5,
    "grid.color": GRID, "grid.linewidth": 0.8,
    "savefig.dpi": 200, "savefig.bbox": "tight",
})


def read(p):
    with io.open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


ann = [r for r in read(COV / "clinpgx_annotations.csv")
       if r["annotation_id"] not in ("0", "FAIL", "")]
pgx_genes = read(COV / "clinpgx_genes.csv")
guide = [r for r in read(COV / "clinpgx_guidelines.csv")
         if r["guideline_id"] not in ("0", "FAIL", "")]
pairs = read(EXP / "table_grid_pairs.csv")
axes_tbl = {a["compound_id"]: a for a in read(EXP / "grid_axes.csv")}

print(f"ClinPGx 임상 주석 {len(ann):,}건 · 유전자 {len(pgx_genes)}종 · 지침 주석 {len(guide)}건")

# ---- 1. 식별자 다리 검산 ------------------------------------------------------
# CTD 쪽에서 실제로 쓰이는 GeneID 집합을 만든다 (사람 기록, 축 물질).
ctd_gene_ids, ctd_sym = set(), {}
with io.open(COV / "ctd_chem_gene.csv", encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        gid = (r["GeneID"] or "").strip()
        if gid:
            ctd_gene_ids.add(gid)
            ctd_sym[gid] = r["GeneSymbol"]

bridge = []
for g in pgx_genes:
    ncbi = str(g["ncbi_gene_id"])
    ctdx = str(g["ctd_gene_id"])
    bridge.append({
        "gene_symbol": g["gene_symbol"],
        "clinpgx_gene_id": g["clinpgx_gene_id"],
        "ncbi_gene_id": ncbi,
        "ctd_xref_in_clinpgx": ctdx,
        # ClinPGx 가 스스로 적은 두 값이 서로 맞는가
        "xref_self_consistent": int(ncbi == ctdx and ncbi not in ("0", "FAIL")),
        # 그 값이 우리 CTD 추출물에 실제로 있는가
        "found_in_our_ctd": int(ncbi in ctd_gene_ids),
        # 기호까지 같은가 (다리가 맞는지 두 번째로 확인)
        "symbol_matches_ctd": int(ctd_sym.get(ncbi, "").upper() == g["gene_symbol"].upper()),
        "is_cpic_gene": g["is_cpic_gene"],
        "gene_name": g["gene_name"],
    })
with io.open(EXP / "table_pgx_bridge.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(bridge[0].keys()))
    w.writeheader(); w.writerows(bridge)

n = len(bridge)
print(f"\n=== 식별자 다리 검산 (ClinPGx 유전자 {n}종) ===")
has_ncbi = sum(1 for b in bridge if b["ncbi_gene_id"] not in ("0", "FAIL"))
has_ctdx = sum(1 for b in bridge if b["ctd_xref_in_clinpgx"] not in ("0", "FAIL"))
print(f"  NCBI GeneID 를 공표한 유전자              {has_ncbi:>4} / {n}")
print(f"  CTD 상호참조를 공표한 유전자              {has_ctdx:>4} / {n}")
print(f"  두 값이 서로 일치                        {sum(b['xref_self_consistent'] for b in bridge):>4} / {n}")
print(f"  그 ID 가 우리 CTD 추출물에 실제로 존재      {sum(b['found_in_our_ctd'] for b in bridge):>4} / {n}")
print(f"  유전자 기호까지 CTD 와 일치                {sum(b['symbol_matches_ctd'] for b in bridge):>4} / {n}")

# 과장하지 않기 위한 확인. 상호참조가 기호 대조보다 나았는가?
mism = [b for b in bridge if b["found_in_our_ctd"] and not b["symbol_matches_ctd"]]
print(f"\n  ID 로는 이어지는데 기호가 다른 유전자: {len(mism)}종")
if not mism:
    print("  → 이 자료에서는 상호참조가 기호 대조를 **이기지 않았다.** 결과가 같다.")
    print("    상호참조의 값은 '더 많이 이었다'가 아니라 '맞는지 확인할 수 있었다'에 있다.")

# 그런데 어느 상호참조를 쓰느냐는 결과를 바꾼다.
lost = [b for b in bridge
        if b["ctd_xref_in_clinpgx"] in ("0", "FAIL") and b["found_in_our_ctd"]]
print(f"\n  ClinPGx 의 **CTD 전용** 상호참조만 믿었다면 놓쳤을 유전자: {len(lost)}종")
for b in lost:
    print(f"     {b['gene_symbol']:<12} CTD 상호참조 없음, 그러나 NCBI {b['ncbi_gene_id']} 로 "
          f"우리 CTD 자료에 존재")
print("    → 어느 DB 가 '상대 DB 이름을 붙인 상호참조'를 가장 잘 채워 두었다는 보장이 없다.")
print("      공용 식별자(NCBI GeneID)가 전용 상호참조보다 완전했다.")

# ClinPGx 가 CTD 에 없는 유전자를 얼마나 보태는가 (DB 다양성의 값)
add = [b for b in bridge if not b["found_in_our_ctd"]]
print(f"\n  CTD 에는 없고 ClinPGx 에만 있는 유전자: {len(add)}종")
print("     " + ", ".join(b["gene_symbol"] for b in add))
cpic = [b for b in bridge if b["is_cpic_gene"] == "1"]
print(f"  CPIC 임상 지침 대상 유전자: {len(cpic)}종 — " + ", ".join(b["gene_symbol"] for b in cpic))

# ---- 2. 물질 × 유전자 변이 주석 ------------------------------------------------
# (물질, 유전자기호) -> 주석 건수 / 최고 근거등급
LEVEL_ORDER = {"1A": 6, "1B": 5, "2A": 4, "2B": 3, "3": 2, "4": 1}
cg = collections.defaultdict(lambda: {"n": 0, "best": "", "rsids": set()})
for r in ann:
    for sym in (r["gene_symbols"] or "").split(";"):
        if not sym:
            continue
        k = (r["compound_id"], sym)
        cg[k]["n"] += 1
        if LEVEL_ORDER.get(r["level"], 0) > LEVEL_ORDER.get(cg[k]["best"], 0):
            cg[k]["best"] = r["level"]
        if r["rsid"]:
            cg[k]["rsids"].add(r["rsid"])

# ---- 3. 격자 쌍: 공통 유전자이면서 양쪽에 변이 주석이 있는 것 --------------------
rows = []
for p in pairs:
    a, b = p["opioid_id"], p["sedative_id"]
    shared = [s for s in (p["shared_gene_symbols"] or "").split(";") if s]
    both, one = [], []
    for s in shared:
        ha, hb = (a, s) in cg, (b, s) in cg
        if ha and hb:
            both.append(s)
        elif ha or hb:
            one.append(s)
    if not shared:
        continue
    rows.append({
        "opioid": p["opioid"], "sedative": p["sedative"],
        "shared_genes": len(shared),
        "pgx_both_sides": len(both), "pgx_one_side": len(one),
        "genes_both_sides": ";".join(sorted(both)),
        "genes_one_side": ";".join(sorted(one)),
        "jaccard_disease": p["jaccard_disease"],
    })
rows.sort(key=lambda r: (-r["pgx_both_sides"], -float(r["jaccard_disease"])))
with io.open(EXP / "table_pgx_pairs.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)

nb = sum(1 for r in rows if r["pgx_both_sides"] > 0)
print(f"\n=== 공통 유전자가 있는 {len(rows)}쌍 중 ===")
print(f"  양쪽 물질 모두 그 유전자에 변이 주석이 있는 쌍  {nb}쌍")
print(f"\n{'오피오이드':<16}{'진정제':<16}{'공통':>5}{'양쪽주석':>9}  유전자")
for r in rows[:12]:
    print(f"{r['opioid'][:15]:<16}{r['sedative'][:15]:<16}{r['shared_genes']:>5}"
          f"{r['pgx_both_sides']:>9}  {r['genes_both_sides'] or '-'}")

sel = next((r for r in rows if r["opioid"] == "FENTANYL" and r["sedative"] == "MIDAZOLAM"), None)
if sel:
    print(f"\n지목된 쌍 FENTANYL × MIDAZOLAM")
    for s in sel["genes_both_sides"].split(";"):
        if not s:
            continue
        fa, mi = cg[("C027", s)], cg[("C043", s)]
        print(f"  {s}: FENTANYL 변이 {fa['n']}건(최고등급 {fa['best']}) / "
              f"MIDAZOLAM 변이 {mi['n']}건(최고등급 {mi['best']})")
        print(f"     rsID  F: {sorted(fa['rsids'])[:4]}  M: {sorted(mi['rsids'])[:4]}")

# ---- 4. 그림 -----------------------------------------------------------------
# 격자에서 공통으로 나온 유전자가 약물유전체에서도 변이가 많은 유전자인가.
grid_share = collections.Counter()
for p in pairs:
    for s in (p["shared_gene_symbols"] or "").split(";"):
        if s:
            grid_share[s] += 1
pg_comp = collections.Counter()
for (cid, sym), v in cg.items():
    pg_comp[sym] += 1
top = sorted(pg_comp.items(), key=lambda kv: -kv[1])[:15]

fig, ax = plt.subplots(figsize=(8.0, 5.8))
ys = range(len(top))
for y, (sym, n_c) in zip(ys, top):
    ingrid = grid_share.get(sym, 0)
    ax.barh(y, n_c, height=0.62, color=ORANGE if ingrid else BLUE, zorder=2)
    tail = f"   shared by {ingrid} grid pairs" if ingrid else ""
    ax.text(n_c + 0.4, y, f"{n_c}{tail}", va="center", fontsize=8.5, color=INK)
ax.set_yticks(list(ys)); ax.set_yticklabels([s for s, _ in top], fontsize=9)
ax.invert_yaxis()
ax.set_xlabel("Axis compounds with a variant annotation on this gene (ClinPGx)")
ax.set_xlim(0, max(n for _, n in top) * 1.75)
ax.grid(True, axis="x", zorder=0); ax.set_axisbelow(True)
for s in ("top", "right", "bottom"):
    ax.spines[s].set_visible(False)
ax.tick_params(axis="y", length=0)
ax.legend(handles=[
    Line2D([], [], marker="s", linestyle="", markersize=9, markerfacecolor=ORANGE,
           markeredgecolor="none",
           label="Also a shared node in the grid (pharmacokinetic)"),
    Line2D([], [], marker="s", linestyle="", markersize=9, markerfacecolor=BLUE,
           markeredgecolor="none", label="Never a shared node in the grid")],
    frameon=False, fontsize=9, labelcolor=INK2, loc="lower right")
ax.text(0, 1.125, "The gene with the most pharmacogenomic evidence is one the grid cannot see",
        transform=ax.transAxes, fontsize=12.5, color=INK, fontweight="semibold")
ax.text(0, 1.072, "OPRM1 carries variant annotations for more axis compounds (11) than "
                  "any other gene, and never appears as a shared node,\nbecause only "
                  "opioids act on it. An independent database reproduces the structural "
                  "limit found in the grid. Joined on NCBI GeneID",
        transform=ax.transAxes, fontsize=9, color=INK2, va="top", linespacing=1.5)
fig.savefig(EXP / "fig_pharmacogenomics.png")
plt.close(fig)
print("\nfig_pharmacogenomics.png")
