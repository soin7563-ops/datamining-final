"""가산점 ① — 정신질환과의 연관성. MeSH 트리 번호로 판정한다.

판정 근거를 우리 밖에 둔다
  질환 이름에 키워드가 들어가는지로 세지 않는다. 이 프로젝트에서 이름 대조는
  세 번 실패했다. CTD 가 배포하는 질환 어휘집의 **TreeNumbers** 를 쓴다.
    F03  Mental Disorders        (정신질환)
    C10  Nervous System Diseases (신경계질환)
  한 질환이 두 트리에 모두 속할 수 있다 (우리 자료에서 263건). 합산하지 않는다.

왜 격자 분석의 연장인가
  주 분석에서 오피오이드 × 진정제의 공통 노드는 결과(질환) 층에서만 나타났다.
  그 결과 층이 **무엇으로 이루어져 있는가**를 묻는 것이 이 절이다.
  호흡·순환 같은 급성 결과와 인지·정신 증상은 성격이 다르므로 나누어 본다.

출력
  experiment/table_psychiatric_nodes.csv  F03 노드별 오피오이드·진정제 보유 물질 수
  experiment/table_psychiatric_pairs.csv  격자 쌍별 공통 F03 / C10 노드
  experiment/fig_psychiatric.png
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
BLUE, ORANGE, INK, INK2 = "#257de0", "#f47230", "#191919", "#666666"
GRID, AXIS = "#e7e7e7", "#c2c2c2"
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


axes_tbl = {a["compound_id"]: a for a in read(EXP / "grid_axes.csv")
            if a["axis"] in ("opioid", "sedative")}
tree = {t["DiseaseID"]: t for t in read(COV / "ctd_disease_tree.csv")}
F03 = {d for d, t in tree.items() if t["is_F03_mental"] == "1"}
C10 = {d for d, t in tree.items() if t["is_C10_nervous"] == "1"}
print(f"질환 어휘집 {len(tree):,}건 — F03 정신질환 {len(F03)} · C10 신경계 {len(C10)} · "
      f"양쪽 {len(F03 & C10)}")

# ---- 축 물질의 직접근거 질환 --------------------------------------------------
dis = collections.defaultdict(set)
dname = {}
with io.open(COV / "ctd_chem_disease.csv", encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        if r["compound_id"] not in axes_tbl:
            continue
        if "marker/mechanism" not in {t.strip() for t in (r["DirectEvidence"] or "").split("|")}:
            continue
        did = (r["DiseaseID"] or "").strip()
        if did:
            dis[r["compound_id"]].add(did)
            dname.setdefault(did, r["DiseaseName"])

allnodes = set().union(*dis.values()) if dis else set()
notree = [d for d in allnodes if d not in tree]
print(f"\n축 물질 {len(dis)}종의 직접근거 질환 노드 {len(allnodes)}개")
print(f"  F03 정신질환  {len(allnodes & F03):>4}개")
print(f"  C10 신경계    {len(allnodes & C10):>4}개")
print(f"  양쪽          {len(allnodes & F03 & C10):>4}개  (합산하면 이만큼 두 번 센다)")
print(f"  어느 쪽도 아님 {len(allnodes - F03 - C10):>4}개")
if notree:
    print(f"  !! 어휘집에 트리 번호가 없는 노드 {len(notree)}개 — 분류 보류")

# ---- F03 노드별 보유 물질 수 --------------------------------------------------
op_ids = {c for c, a in axes_tbl.items() if a["axis"] == "opioid"}
rows = []
for did in sorted(allnodes & F03):
    holders = {c for c, s in dis.items() if did in s}
    rows.append({
        "DiseaseID": did, "DiseaseName": dname.get(did, tree[did]["DiseaseName"]),
        "n_opioid": len(holders & op_ids),
        "n_sedative": len(holders - op_ids),
        "n_total": len(holders),
        "also_C10": int(did in C10),
        "opioids": ";".join(sorted(axes_tbl[c]["name_inn"] for c in holders & op_ids)),
        "sedatives": ";".join(sorted(axes_tbl[c]["name_inn"] for c in holders - op_ids)),
    })
rows.sort(key=lambda r: (-r["n_total"], r["DiseaseName"]))
with io.open(EXP / "table_psychiatric_nodes.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)

both = [r for r in rows if r["n_opioid"] > 0 and r["n_sedative"] > 0]
print(f"\nF03 노드 {len(rows)}개 중 오피오이드·진정제 **양쪽**에 기록된 것: {len(both)}개")
print(f"{'질환':<44}{'오피오이드':>10}{'진정제':>8}{'C10도':>7}")
for r in both[:16]:
    print(f"{r['DiseaseName'][:43]:<44}{r['n_opioid']:>10}{r['n_sedative']:>8}"
          f"{'예' if r['also_C10'] else '':>7}")

# ---- 격자 쌍별 공통 정신질환 노드 ----------------------------------------------
pairs = read(EXP / "table_grid_pairs.csv")
prow = []
for p in pairs:
    a, b = p["opioid_id"], p["sedative_id"]
    sa, sb = dis.get(a, set()), dis.get(b, set())
    sh = sa & sb
    prow.append({
        "opioid": p["opioid"], "sedative": p["sedative"],
        "shared_total": len(sh),
        "shared_F03": len(sh & F03), "shared_C10": len(sh & C10),
        "shared_other": len(sh - F03 - C10),
        "shared_F03_names": ";".join(sorted(dname.get(d, "") for d in sh & F03)),
    })
prow.sort(key=lambda r: (-r["shared_F03"], -r["shared_total"]))
with io.open(EXP / "table_psychiatric_pairs.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(prow[0].keys()))
    w.writeheader(); w.writerows(prow)

n_any = sum(1 for r in prow if r["shared_F03"] > 0)
print(f"\n격자 4,453쌍 중 공통 정신질환 노드가 있는 쌍: {n_any}쌍")
sel = next(r for r in prow if r["opioid"] == "FENTANYL" and r["sedative"] == "MIDAZOLAM")
print(f"지목된 쌍 FENTANYL × MIDAZOLAM — 공통 {sel['shared_total']}개 중 "
      f"F03 {sel['shared_F03']} · C10 {sel['shared_C10']} · 그 외 {sel['shared_other']}")
print(f"  공통 정신질환: {sel['shared_F03_names']}")

# ---- 그림 --------------------------------------------------------------------
top = both[:14]
fig, ax = plt.subplots(figsize=(8.0, 6.0))
h = 0.38
ys = range(len(top))
for y, r in zip(ys, top):
    ax.barh(y - h / 2, r["n_opioid"], height=h, color=BLUE, zorder=2)
    ax.barh(y + h / 2, r["n_sedative"], height=h, color=ORANGE, zorder=2)
    ax.text(r["n_opioid"] + 0.3, y - h / 2, r["n_opioid"], va="center",
            fontsize=8.5, color=INK)
    ax.text(r["n_sedative"] + 0.3, y + h / 2, r["n_sedative"], va="center",
            fontsize=8.5, color=INK)
ax.set_yticks(list(ys))
ax.set_yticklabels([r["DiseaseName"] + ("  ◆" if r["also_C10"] else "") for r in top],
                   fontsize=8.5)
ax.invert_yaxis()
ax.set_xlabel("Compounds with direct evidence for this psychiatric node")
ax.set_xlim(0, max(max(r["n_opioid"], r["n_sedative"]) for r in top) * 1.18)
ax.grid(True, axis="x", zorder=0); ax.set_axisbelow(True)
for s in ("top", "right", "bottom"):
    ax.spines[s].set_visible(False)
ax.tick_params(axis="y", length=0)
ax.legend(handles=[
    Line2D([], [], marker="s", linestyle="", markersize=9, markerfacecolor=BLUE,
           markeredgecolor="none", label="of 73 opioids"),
    Line2D([], [], marker="s", linestyle="", markersize=9, markerfacecolor=ORANGE,
           markeredgecolor="none", label="of 61 sedatives")],
    frameon=False, fontsize=9, labelcolor=INK2, loc="lower right")
ax.text(0, 1.125, "Psychiatric outcomes are recorded for both drug classes",
        transform=ax.transAxes, fontsize=12.5, color=INK, fontweight="semibold")
ax.text(0, 1.072, f"The top {len(top)} of the {len(both)} nodes recorded for both "
                  f"classes, out of {len(rows)} assigned to MeSH tree F03.\n"
                  f"◆ marks a node that also belongs to C10 (nervous-system "
                  f"disease), which is why the two trees are never summed",
        transform=ax.transAxes, fontsize=9, color=INK2, va="top", linespacing=1.5)
fig.savefig(EXP / "fig_psychiatric.png")
plt.close(fig)
print("\nfig_psychiatric.png")
