"""격자 분석 결과를 그림으로 만든다. matplotlib 만 쓴다 (공지 배점 3).

그림
  fig_level_inversion.png   층위 역전 — 이 보고서의 핵심 주장
  fig_grid_two_levels.png   격자 4,453칸을 두 층위에서 (같은 색 척도)
  fig_mechanism_split.png   공통 유전자의 작용 유형 — 왜 역전이 일어나는가
  fig_hub_tradeoff.png      허브 제거가 무엇을 지우는가

색 규칙 (dataviz 기준)
  연속형 = 파랑 한 색 계단, 밝은 쪽이 0에 가깝다. 0 은 회색으로 빼서 '없음'을 구분한다.
  범주형 = 고정 순서 3칸(파랑·주황·아쿠아). 주황·아쿠아는 흰 배경 대비 3:1 미만이라
           **직접 라벨을 반드시 붙인다**(relief 규칙). 색만으로 뜻을 전하지 않는다.
  축·격자선은 뒤로 물린다. 모든 숫자는 먹색 글자로 적는다 (계열 색을 글자에 쓰지 않는다).
"""
import collections
import csv
import io
import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = pathlib.Path(__file__).resolve().parents[1]
EXP = ROOT / "experiment"

# ---- 색 ----------------------------------------------------------------------
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, INK2 = "#191919", "#666666"
GRID, AXIS, EMPTY = "#e7e7e7", "#c2c2c2", "#f2f2f2"
SEQ = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]

for f in ("Malgun Gothic", "Segoe UI", "DejaVu Sans"):
    pass
plt.rcParams.update({
    "font.family": ["Malgun Gothic", "Segoe UI", "DejaVu Sans"],
    "axes.unicode_minus": False,
    "figure.facecolor": "white", "axes.facecolor": "white",
    "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "axes.linewidth": 0.8,
    "xtick.color": INK2, "ytick.color": INK2,
    "xtick.labelsize": 8.5, "ytick.labelsize": 8.5,
    "axes.titlesize": 12, "axes.labelsize": 9.5,
    "grid.color": GRID, "grid.linewidth": 0.8,
    "savefig.dpi": 200, "savefig.bbox": "tight",
})


def read(p):
    with io.open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


pairs = read(EXP / "table_grid_pairs.csv")
for r in pairs:
    for k in ("shared_genes", "shared_disease", "shared_disease_nonhub",
              "genes_a", "genes_b", "disease_a", "disease_b"):
        r[k] = int(r[k])
    for k in ("jaccard_gene", "jaccard_disease"):
        r[k] = float(r[k])
ctrl = read(EXP / "table_controls.csv")
axes_tbl = read(EXP / "grid_axes.csv")
hubs = read(EXP / "table_hub_diseases.csv")

SEL = next(r for r in pairs if r["opioid"] == "FENTANYL" and r["sedative"] == "MIDAZOLAM")


def strip(ax, keep=("left", "bottom")):
    for s in ("top", "right", "left", "bottom"):
        ax.spines[s].set_visible(s in keep)


# =============================================================================
# 그림 1 — 층위 역전
# =============================================================================
plotted = [r for r in pairs if r["shared_genes"] > 0 or r["shared_disease"] > 0]
fig, ax = plt.subplots(figsize=(7.6, 6.6))
lim = 0.42
ax.plot([0, lim], [0, lim], color=AXIS, linewidth=1.0, linestyle=(0, (4, 3)), zorder=1)
ax.text(0.335, 0.329, "levels agree", color=INK2, fontsize=8.5,
        ha="center", va="bottom", rotation=45, rotation_mode="anchor")
ax.scatter([r["jaccard_gene"] for r in plotted], [r["jaccard_disease"] for r in plotted],
           s=26, color=BLUE, alpha=0.30, linewidths=0, zorder=2)

MARK = {"positive_control": ("positive control\nsame target (GABA-A)", (26, 16)),
        "bias_control": ("bias control — no known relation\n79% of its evidence from "
                         "one paper", (16, -52)),
        "selected_pair": ("selected pair\ndifferent targets, same outcome", (-14, 30))}
for c in ctrl:
    x, y = float(c["jaccard_gene"]), float(c["jaccard_disease"])
    lab, off = MARK[c["role"]]
    ax.scatter([x], [y], s=120, facecolor="white", edgecolor=ORANGE,
               linewidths=2.0, zorder=4)
    ax.annotate(f"{c['name_a']} × {c['name_b']}\n{lab}",
                (x, y), textcoords="offset points", xytext=off,
                fontsize=8.5, color=INK, linespacing=1.35, zorder=5,
                ha="right" if off[0] < 0 else "left",
                arrowprops=dict(arrowstyle="-", color=AXIS, linewidth=0.9,
                                shrinkA=0, shrinkB=9))

ax.set_xlim(-0.012, lim); ax.set_ylim(-0.012, lim)
ax.set_xlabel("Gene-level Jaccard  (shared human genes / union)")
ax.set_ylabel("Outcome-level Jaccard  (shared disease nodes / union)")
ax.grid(True, zorder=0); ax.set_axisbelow(True); strip(ax)
ax.legend(handles=[
    Line2D([], [], marker="o", linestyle="", markersize=7, markerfacecolor=BLUE,
           markeredgecolor="none", alpha=0.6, label=f"{len(plotted)} grid pairs"),
    Line2D([], [], marker="o", linestyle="", markersize=9, markerfacecolor="white",
           markeredgecolor=ORANGE, markeredgewidth=2,
           label="Pre-registered controls and the selected pair")],
    frameon=False, fontsize=9, labelcolor=INK2, loc="upper right",
    bbox_to_anchor=(1.0, 0.99))
ax.text(0, 1.105, "The same pair looks different at each level",
        transform=ax.transAxes,
        fontsize=12.5, color=INK, fontweight="semibold")
ax.text(0, 1.045, f"The {len(plotted)} of 4,453 opioid × sedative pairs with a shared "
                  f"node at either level. The remaining\n{len(pairs)-len(plotted):,} "
                  f"are zero at both levels and would pile up on the origin, so they "
                  f"are declared, not drawn",
        transform=ax.transAxes, fontsize=9, color=INK2, va="top", linespacing=1.5)
fig.savefig(EXP / "fig_level_inversion.png")
plt.close(fig)
print("fig_level_inversion.png")

# =============================================================================
# 그림 2 — 격자 두 장, 색 척도를 공유한다
# =============================================================================
OPI = [a for a in axes_tbl if a["axis"] == "opioid"]
SED = [a for a in axes_tbl if a["axis"] == "sedative"]
# 축 라벨용 묶음. 1~3종짜리 소계열은 라벨이 서로 겹쳐 읽을 수 없으므로 표시할 때만 묶는다.
# 물질별 원래 subclass 는 grid_axes.csv 와 table_grid_* 에 그대로 남아 있다.
# 라벨은 영문이다. 보고서 본문이 영문이므로 그림 안의 글자도 영문이어야 한다.
DISP_O = {"morphinan": "Morphinans", "fentanyl_analogue": "Fentanyl analogues",
          "phenylpiperidine": "Phenylpiperidines",
          "diphenylpropylamine": "Diphenylpropylamines",
          "methadone": "Methadones", "methadol": "Methadones",
          "benzomorphan": "Benzomorphans", "nitazene": "Nitazenes",
          "oripavine": "Other", "prodine": "Other", "thiambutene": "Other",
          "synthetic_opioid": "Other", "other_synthetic": "Other"}
DISP_S = {"benzodiazepine": "Benzodiazepines", "barbiturate": "Barbiturates",
          "z_drug": "Z-drugs, other", "other_depressant": "Z-drugs, other"}
OSUB = ["morphinan", "fentanyl_analogue", "phenylpiperidine", "diphenylpropylamine",
        "methadone", "methadol", "benzomorphan", "nitazene",
        "oripavine", "prodine", "thiambutene", "synthetic_opioid", "other_synthetic"]
SSUB = ["benzodiazepine", "barbiturate", "z_drug", "other_depressant"]
opi = sorted(OPI, key=lambda a: (OSUB.index(a["subclass"]), a["name_inn"]))
sed = sorted(SED, key=lambda a: (SSUB.index(a["subclass"]), a["name_inn"]))
for a in opi:
    a["disp"] = DISP_O[a["subclass"]]
for a in sed:
    a["disp"] = DISP_S[a["subclass"]]
oix = {a["compound_id"]: i for i, a in enumerate(opi)}
six_ = {a["compound_id"]: i for i, a in enumerate(sed)}

val = {k: [[0] * len(sed) for _ in opi] for k in ("shared_genes", "shared_disease")}
for r in pairs:
    for k in val:
        val[k][oix[r["opioid_id"]]][six_[r["sedative_id"]]] = r[k]

vmax = max(max(max(row) for row in val[k]) for k in val)
bounds = [0, 1, 2, 4, 8, 16, 32, vmax + 1]
cmap = ListedColormap([EMPTY] + SEQ[: len(bounds) - 2])
norm = BoundaryNorm(bounds, cmap.N)


def groups(items, key):
    out, start = [], 0
    for i in range(1, len(items) + 1):
        if i == len(items) or items[i][key] != items[start][key]:
            out.append((items[start][key], start, i))
            start = i
    return out


ogrp, sgrp = groups(opi, "disp"), groups(sed, "disp")
fig, axs = plt.subplots(1, 2, figsize=(13.2, 7.2))
for ax, k, title in zip(axs, ("shared_genes", "shared_disease"),
                        ("Gene level — shared human genes",
                         "Outcome level — shared disease nodes")):
    ax.imshow(val[k], cmap=cmap, norm=norm, aspect="auto", interpolation="nearest")
    for _, s, e in ogrp[1:]:
        ax.axhline(s - 0.5, color="white", linewidth=2.2)
    for _, s, e in sgrp[1:]:
        ax.axvline(s - 0.5, color="white", linewidth=2.2)
    ax.set_yticks([(s + e - 1) / 2 for _, s, e in ogrp])
    ax.set_yticklabels([f"{n}  n={e-s}" for n, s, e in ogrp], fontsize=8.6)
    ax.set_xticks([(s + e - 1) / 2 for _, s, e in sgrp])
    # 바르비투르산계(11종)와 Z-drug(10종)는 칸이 좁아 라벨이 맞닿는다. 줄여 쓴다.
    ax.set_xticklabels([f"{n}\nn={e-s}" for n, s, e in sgrp], fontsize=8.2)
    ax.tick_params(length=0)
    nz = sum(1 for row in val[k] for v in row if v > 0)
    ax.set_title(f"{title}\n", color=INK, loc="left", fontsize=11.5,
                 fontweight="semibold")
    ax.text(0, 1.012, f"{nz:,} of 4,453 cells carry a shared node   ·   max "
                      f"{max(max(r) for r in val[k])}",
            transform=ax.transAxes, fontsize=9, color=INK2)
    for s in ("top", "right", "left", "bottom"):
        ax.spines[s].set_visible(False)
    # 지목된 쌍을 표시한다
    ax.add_patch(Rectangle((six_[SEL["sedative_id"]] - 0.5, oix[SEL["opioid_id"]] - 0.5),
                           1, 1, fill=False, edgecolor=ORANGE, linewidth=2.0, zorder=5))

axs[0].set_ylabel("73 opioids", labelpad=8)
axs[1].set_ylabel("")
axs[1].set_yticklabels([])
fig.text(0.5, -0.005, "61 sedatives   ·   the row and column labels are display "
                      "groupings; the per-compound subclass is in grid_axes.csv",
         ha="center", color=INK2, fontsize=9)
cb = fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), ax=axs,
                  fraction=0.022, pad=0.015, ticks=bounds[:-1])
cb.ax.set_yticklabels(["0\n(none)", "1", "2", "4", "8", "16", "32"], fontsize=8.5)
cb.outline.set_visible(False)
cb.ax.tick_params(length=0, colors=INK2)
cb.set_label("Shared nodes (one scale for both panels)", color=INK2, fontsize=9)
fig.suptitle("One grid, two levels, two different pictures   "
             "— the orange outline is FENTANYL × MIDAZOLAM, selected by the "
             "pre-registered rule",
             color=INK, fontsize=12.5, x=0.012, ha="left", y=0.985,
             fontweight="semibold")
fig.savefig(EXP / "fig_grid_two_levels.png")
plt.close(fig)
print("fig_grid_two_levels.png")

# =============================================================================
# 그림 3 — 공통 유전자의 작용 유형
# =============================================================================
PK_PREFIX = ("CYP", "UGT", "SULT", "NAT", "GST", "FMO", "CES", "ABC", "SLCO", "SLC22")
# build_grid.py 의 PD_PREFIX 와 같은 이유로 HTR 은 번호까지 붙인다.
PD_PREFIX = ("OPR", "GABR", "GABBR", "DRD", "ADRA", "ADRB", "CHRM", "CHRNA",
             "CHRNB", "GRIN", "GRIA", "GRM", "SCN", "CACNA", "KCN", "SLC6A",
             "SLC18A") + tuple(f"HTR{i}" for i in range(1, 8))


def kind(s):
    s = s.upper()
    if s.startswith(PD_PREFIX):
        return "Pharmacodynamic (receptor, transporter)"
    if s.startswith(PK_PREFIX):
        return "Pharmacokinetic (metabolising enzyme, efflux pump)"
    return "Other (signalling, inflammation)"


cnt = collections.Counter()
for r in pairs:
    for g in (r["shared_gene_symbols"] or "").split(";"):
        if g:
            cnt[g] += 1
items = sorted(cnt.items(), key=lambda kv: -kv[1])[:16]
COLORS = {"Pharmacokinetic (metabolising enzyme, efflux pump)": BLUE,
          "Pharmacodynamic (receptor, transporter)": ORANGE,
          "Other (signalling, inflammation)": AQUA}

fig, ax = plt.subplots(figsize=(7.6, 5.6))
ys = range(len(items))
for y, (g, n) in zip(ys, items):
    ax.barh(y, n, height=0.62, color=COLORS[kind(g)], zorder=2)
    ax.text(n + vmax * 0.004 + 1.2, y, str(n), va="center", fontsize=9, color=INK)
ax.set_yticks(list(ys)); ax.set_yticklabels([g for g, _ in items], fontsize=9)
ax.invert_yaxis()
ax.set_xlabel("Grid pairs sharing this gene")
ax.set_xlim(0, max(n for _, n in items) * 1.13)
ax.grid(True, axis="x", zorder=0); ax.set_axisbelow(True); strip(ax, keep=("left",))
ax.tick_params(axis="y", length=0)
ax.legend(handles=[Line2D([], [], marker="s", linestyle="", markersize=9,
                          markerfacecolor=c, markeredgecolor="none", label=k)
                   for k, c in COLORS.items()],
          frameon=False, fontsize=9, labelcolor=INK2, loc="lower right")
ax.text(0, 1.135, "Almost every shared gene means 'metabolised by the same enzyme'",
        transform=ax.transAxes, fontsize=12.5, color=INK, fontweight="semibold")
ax.text(0, 1.075, "Opioids act at OPRM1 and benzodiazepines at GABRA1. These are "
                  "different genes, so convergence on\na shared target leaves no "
                  "shared node at the gene level",
        transform=ax.transAxes, fontsize=9, color=INK2, va="top", linespacing=1.5)
fig.savefig(EXP / "fig_mechanism_split.png")
plt.close(fig)
print("fig_mechanism_split.png")

# =============================================================================
# 그림 4 — 허브 제거의 대가
# =============================================================================
sel_shared = set()
for r in pairs:
    if r is SEL:
        pass
# 지목된 쌍이 실제로 공유하는 질환(허브 포함)은 table_controls 생성과 같은 규칙이므로
# 여기서는 허브 순위표와 지목 쌍의 공통 노드를 대조하기 위해 원본을 다시 읽는다.
import csv as _csv
mm = collections.defaultdict(set)
with io.open(ROOT / "data" / "coverage" / "ctd_chem_disease.csv",
             encoding="utf-8-sig", newline="") as f:
    for r in _csv.DictReader(f):
        if r["compound_id"] not in ("C027", "C043"):
            continue
        if "marker/mechanism" in {t.strip() for t in (r["DirectEvidence"] or "").split("|")}:
            mm[r["compound_id"]].add(r["DiseaseID"].strip())
sel_shared = mm["C027"] & mm["C043"]

top = [h for h in hubs if h["is_hub_at_24"] == "1"]
fig, ax = plt.subplots(figsize=(8.2, 6.4))
for i, h in enumerate(top):
    inside = h["DiseaseID"] in sel_shared
    ax.barh(i, int(h["n_axis_compounds"]), height=0.62,
            color=ORANGE if inside else BLUE, zorder=2)
    ax.text(int(h["n_axis_compounds"]) + 0.4, i, h["n_axis_compounds"],
            va="center", fontsize=8.5, color=INK)
ax.set_yticks(range(len(top)))
ax.set_yticklabels([h["DiseaseName"] for h in top], fontsize=8.5)
ax.invert_yaxis()
ax.set_xlabel("Axis compounds carrying this disease node (of 72)")
ax.set_xlim(0, 37)
ax.grid(True, axis="x", zorder=0); ax.set_axisbelow(True); strip(ax, keep=("left",))
ax.tick_params(axis="y", length=0)
n_in = sum(1 for h in top if h["DiseaseID"] in sel_shared)
ax.legend(handles=[
    Line2D([], [], marker="s", linestyle="", markersize=9, markerfacecolor=ORANGE,
           markeredgecolor="none",
           label=f"Shared by the selected pair ({n_in})"),
    Line2D([], [], marker="s", linestyle="", markersize=9, markerfacecolor=BLUE,
           markeredgecolor="none", label=f"Not shared ({len(top)-n_in})")],
    frameon=False, fontsize=9, labelcolor=INK2, loc="lower right")
ax.text(0, 1.115, "The hub filter removes the outcomes that matter most",
        transform=ax.transAxes, fontsize=12.5, color=INK, fontweight="semibold")
ax.text(0, 1.065, "The 24 nodes removed by C2. Respiratory insufficiency (6th), coma "
                  "(7th), apnea (15th) and hypoxia (17th)\nare all among them. "
                  "Frequent is not the same as uninformative",
        transform=ax.transAxes, fontsize=9, color=INK2, va="top", linespacing=1.5)
fig.savefig(EXP / "fig_hub_tradeoff.png")
plt.close(fig)
print("fig_hub_tradeoff.png")
print(f"\n지목된 쌍이 공유하는 질환 {len(sel_shared)}개 중 허브 상위 24개에 드는 것: {n_in}개")
