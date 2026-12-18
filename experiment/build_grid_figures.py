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
ax.text(0.335, 0.329, "두 층위가 같은 값", color=INK2, fontsize=8.5,
        ha="center", va="bottom", rotation=45, rotation_mode="anchor")
ax.scatter([r["jaccard_gene"] for r in plotted], [r["jaccard_disease"] for r in plotted],
           s=26, color=BLUE, alpha=0.30, linewidths=0, zorder=2)

MARK = {"positive_control": ("양성 대조\n같은 표적(GABA-A)", (26, 16)),
        "bias_control": ("편향 대조 — 알려진 관계 없음\n근거의 79%가 논문 한 편", (16, -52)),
        "selected_pair": ("지목된 조합\n표적은 다르고 결과가 같다", (-14, 30))}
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
ax.set_xlabel("유전자 층 Jaccard  (공통 사람 유전자 / 합집합)")
ax.set_ylabel("질환 층 Jaccard  (공통 질환 노드 / 합집합)")
ax.grid(True, zorder=0); ax.set_axisbelow(True); strip(ax)
ax.legend(handles=[
    Line2D([], [], marker="o", linestyle="", markersize=7, markerfacecolor=BLUE,
           markeredgecolor="none", alpha=0.6, label=f"격자 쌍 {len(plotted)}개"),
    Line2D([], [], marker="o", linestyle="", markersize=9, markerfacecolor="white",
           markeredgecolor=ORANGE, markeredgewidth=2, label="사전 고정 대조군·지목 쌍")],
    frameon=False, fontsize=9, labelcolor=INK2, loc="upper right",
    bbox_to_anchor=(1.0, 0.99))
ax.text(0, 1.105, "같은 조합도 층위에 따라 다르게 보인다", transform=ax.transAxes,
        fontsize=12.5, color=INK, fontweight="semibold")
ax.text(0, 1.045, f"오피오이드 × 진정제 4,453쌍 중 어느 한 층에라도 공통 노드가 있는 "
                  f"{len(plotted)}쌍.\n나머지 {len(pairs)-len(plotted):,}쌍은 "
                  f"두 층 모두 0이라 원점에 겹치므로 생략했다",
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
DISP_O = {"morphinan": "모르피난계", "fentanyl_analogue": "펜타닐 유사체",
          "phenylpiperidine": "페닐피페리딘계", "diphenylpropylamine": "디페닐프로필아민계",
          "methadone": "메타돈계", "methadol": "메타돈계",
          "benzomorphan": "벤조모르판계", "nitazene": "니타젠",
          "oripavine": "그 외", "prodine": "그 외", "thiambutene": "그 외",
          "synthetic_opioid": "그 외", "other_synthetic": "그 외"}
DISP_S = {"benzodiazepine": "벤조디아제핀", "barbiturate": "바르비투르산계",
          "z_drug": "Z-drug · 기타", "other_depressant": "Z-drug · 기타"}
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
                        ("유전자 층 — 공통 사람 유전자 수", "질환 층 — 공통 질환 노드 수")):
    ax.imshow(val[k], cmap=cmap, norm=norm, aspect="auto", interpolation="nearest")
    for _, s, e in ogrp[1:]:
        ax.axhline(s - 0.5, color="white", linewidth=2.2)
    for _, s, e in sgrp[1:]:
        ax.axvline(s - 0.5, color="white", linewidth=2.2)
    ax.set_yticks([(s + e - 1) / 2 for _, s, e in ogrp])
    ax.set_yticklabels([f"{n}  {e-s}종" for n, s, e in ogrp])
    ax.set_xticks([(s + e - 1) / 2 for _, s, e in sgrp])
    ax.set_xticklabels([f"{n}\n{e-s}종" for n, s, e in sgrp])
    ax.tick_params(length=0)
    nz = sum(1 for row in val[k] for v in row if v > 0)
    ax.set_title(f"{title}\n", color=INK, loc="left", fontsize=11.5,
                 fontweight="semibold")
    ax.text(0, 1.012, f"공통 노드가 있는 칸 {nz:,}개 / 4,453   최댓값 "
                      f"{max(max(r) for r in val[k])}",
            transform=ax.transAxes, fontsize=9, color=INK2)
    for s in ("top", "right", "left", "bottom"):
        ax.spines[s].set_visible(False)
    # 지목된 쌍을 표시한다
    ax.add_patch(Rectangle((six_[SEL["sedative_id"]] - 0.5, oix[SEL["opioid_id"]] - 0.5),
                           1, 1, fill=False, edgecolor=ORANGE, linewidth=2.0, zorder=5))

axs[0].set_ylabel("오피오이드 73종", labelpad=8)
axs[1].set_ylabel("")
axs[1].set_yticklabels([])
fig.text(0.5, -0.005, "진정제 61종   ·   라벨은 표시용 묶음이며 물질별 세부 계열은 "
                      "grid_axes.csv 에 그대로 있다",
         ha="center", color=INK2, fontsize=9)
cb = fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), ax=axs,
                  fraction=0.022, pad=0.015, ticks=bounds[:-1])
cb.ax.set_yticklabels(["0\n(없음)", "1", "2", "4", "8", "16", "32"], fontsize=8.5)
cb.outline.set_visible(False)
cb.ax.tick_params(length=0, colors=INK2)
cb.set_label("공통 노드 수 (두 그림이 같은 척도)", color=INK2, fontsize=9)
fig.suptitle("두 층위는 같은 격자에서 다른 그림을 만든다   "
             "— 주황 테두리가 사전 규칙이 지목한 FENTANYL × MIDAZOLAM",
             color=INK, fontsize=12.5, x=0.012, ha="left", y=0.985,
             fontweight="semibold")
fig.savefig(EXP / "fig_grid_two_levels.png")
plt.close(fig)
print("fig_grid_two_levels.png")

# =============================================================================
# 그림 3 — 공통 유전자의 작용 유형
# =============================================================================
PK_PREFIX = ("CYP", "UGT", "SULT", "NAT", "GST", "FMO", "CES", "ABC", "SLCO", "SLC22")
PD_PREFIX = ("OPR", "GABR", "GABBR", "HTR", "DRD", "ADRA", "ADRB", "CHRM", "CHRNA",
             "CHRNB", "GRIN", "GRIA", "GRM", "SCN", "CACNA", "KCN", "SLC6A", "SLC18A")


def kind(s):
    s = s.upper()
    if s.startswith(PD_PREFIX):
        return "약력학 (수용체·수송체)"
    if s.startswith(PK_PREFIX):
        return "약동학 (대사효소·배출펌프)"
    return "그 외 (신호·염증 등)"


cnt = collections.Counter()
for r in pairs:
    for g in (r["shared_gene_symbols"] or "").split(";"):
        if g:
            cnt[g] += 1
items = sorted(cnt.items(), key=lambda kv: -kv[1])[:16]
COLORS = {"약동학 (대사효소·배출펌프)": BLUE, "약력학 (수용체·수송체)": ORANGE,
          "그 외 (신호·염증 등)": AQUA}

fig, ax = plt.subplots(figsize=(7.6, 5.6))
ys = range(len(items))
for y, (g, n) in zip(ys, items):
    ax.barh(y, n, height=0.62, color=COLORS[kind(g)], zorder=2)
    ax.text(n + vmax * 0.004 + 1.2, y, str(n), va="center", fontsize=9, color=INK)
ax.set_yticks(list(ys)); ax.set_yticklabels([g for g, _ in items], fontsize=9)
ax.invert_yaxis()
ax.set_xlabel("이 유전자를 공통으로 가진 격자 쌍의 수")
ax.set_xlim(0, max(n for _, n in items) * 1.13)
ax.grid(True, axis="x", zorder=0); ax.set_axisbelow(True); strip(ax, keep=("left",))
ax.tick_params(axis="y", length=0)
ax.legend(handles=[Line2D([], [], marker="s", linestyle="", markersize=9,
                          markerfacecolor=c, markeredgecolor="none", label=k)
                   for k, c in COLORS.items()],
          frameon=False, fontsize=9, labelcolor=INK2, loc="lower right")
ax.text(0, 1.135, "공통 유전자는 거의 전부 '같은 효소로 대사된다'이다",
        transform=ax.transAxes, fontsize=12.5, color=INK, fontweight="semibold")
ax.text(0, 1.075, "오피오이드는 OPRM1, 벤조디아제핀은 GABRA1 에 작용한다.\n"
                  "서로 다른 유전자이므로 표적 수렴은 유전자 층에 공통 노드를 남기지 않는다",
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
ax.set_xlabel("이 질환 노드를 가진 축 물질의 수 (전체 72종 중)")
ax.set_xlim(0, 37)
ax.grid(True, axis="x", zorder=0); ax.set_axisbelow(True); strip(ax, keep=("left",))
ax.tick_params(axis="y", length=0)
n_in = sum(1 for h in top if h["DiseaseID"] in sel_shared)
ax.legend(handles=[
    Line2D([], [], marker="s", linestyle="", markersize=9, markerfacecolor=ORANGE,
           markeredgecolor="none", label=f"지목된 쌍이 공통으로 가진 노드 ({n_in}개)"),
    Line2D([], [], marker="s", linestyle="", markersize=9, markerfacecolor=BLUE,
           markeredgecolor="none", label=f"그 외 ({len(top)-n_in}개)")],
    frameon=False, fontsize=9, labelcolor=INK2, loc="lower right")
ax.text(0, 1.115, "허브 제거는 임상적으로 가장 중요한 노드를 함께 지운다",
        transform=ax.transAxes, fontsize=12.5, color=INK, fontweight="semibold")
ax.text(0, 1.065, "C2 가 제거하는 상위 24개. 호흡억제(6위)·혼수(7위)·무호흡(15위)·저산소증(17위)이 "
                  "모두 여기 들어간다.\n빈번하다는 것과 정보가 없다는 것은 다르다",
        transform=ax.transAxes, fontsize=9, color=INK2, va="top", linespacing=1.5)
fig.savefig(EXP / "fig_hub_tradeoff.png")
plt.close(fig)
print("fig_hub_tradeoff.png")
print(f"\n지목된 쌍이 공유하는 질환 {len(sel_shared)}개 중 허브 상위 24개에 드는 것: {n_in}개")
