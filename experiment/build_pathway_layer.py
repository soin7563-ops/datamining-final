"""세 번째 층위 — 수렴은 어디서부터 보이기 시작하는가.

지금까지의 결과는 "유전자 층위는 놓치고 결과 층위는 잡는다"였다. 그러면
당연히 따라오는 질문이 있다. **그 사이 어디서부터 보이기 시작하는가.**

경로(pathway)가 그 중간 층이다. 오피오이드 수용체 OPRM1 과 GABA-A 수용체
GABRA1 은 서로 다른 유전자지만 둘 다 KEGG `hsa04080 Neuroactive
ligand-receptor interaction` 에 속한다. 즉 **공통 유전자 없이 공통 경로가
생길 수 있고**, 그것이 "다른 수용체, 같은 계통"의 정식 표현이다.

반드시 함께 적어야 할 것
  경로 집합은 **유전자 집합에서 유도된다.** 물질 → CTD 사람 유전자 →
  KEGG 사람 경로. 따라서 경로 층위는 유전자 층위와 독립된 관측이 아니라
  **같은 근거를 더 거친 지도 위에 다시 투영한 것**이다. 새로운 증거가
  아니라 같은 증거의 다른 해상도다. 보고서는 이 점을 숨기지 않는다.

왜 KEGG 의 약물 경로를 쓰지 않았는가
  펜타닐에 붙은 KEGG 경로는 `Opioid analgesics`, `Opioid receptor agonists`
  로 생물학이 아니라 약물 분류표다. 그것으로 겹침을 세면 "오피오이드끼리
  오피오이드 분류를 공유한다"는 순환논증이 된다.

출력
  experiment/table_receptors.csv       수용체가 어느 쪽에만 나타나는가
  experiment/table_pathway_nodes.csv   경로별 축 물질 수
  experiment/table_pathway_pairs.csv   쌍마다 공통 경로
  experiment/fig_receptor_split.png
  experiment/fig_three_levels.png
"""
import collections
import csv
import io
import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = pathlib.Path(__file__).resolve().parents[1]
EXP, COV = ROOT / "experiment", ROOT / "data" / "coverage"

BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, INK2 = "#191919", "#666666"
GRID, AXIS, EMPTY = "#e7e7e7", "#c2c2c2", "#f2f2f2"
plt.rcParams.update({
    "font.family": ["Malgun Gothic", "Segoe UI", "DejaVu Sans"],
    "axes.unicode_minus": False,
    "figure.facecolor": "white", "axes.facecolor": "white",
    "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "axes.linewidth": 0.8,
    "xtick.color": INK2, "ytick.color": INK2,
    "grid.color": GRID, "grid.linewidth": 0.8,
})

N_HUB_PATH = 24          # 질환 층위와 같은 값을 쓴다. 따로 고를 이유가 없다.


def read(p):
    with io.open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


axes = {a["compound_id"]: a for a in read(EXP / "grid_axes.csv")
        if a["axis"] in ("opioid", "sedative")}
OP = {c for c, a in axes.items() if a["axis"] == "opioid"}
SE = {c for c, a in axes.items() if a["axis"] == "sedative"}

# ---- 물질 -> 사람 유전자 -----------------------------------------------------------
gset, sym = collections.defaultdict(set), {}
with io.open(COV / "ctd_chem_gene.csv", encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        if r["compound_id"] in axes and r["Organism"] == "Homo sapiens":
            gid = (r["GeneID"] or "").strip()
            if gid:
                gset[r["compound_id"]].add(gid)
                sym[gid] = r["GeneSymbol"]

# ---- 1. 수용체는 어느 쪽에만 나타나는가 ------------------------------------------------
#   접두사만으로 유전자족을 고르면 약어가 충돌한다. HTR 로 거르면 세로토닌
#   수용체가 아닌 HTRA1(세린 단백질분해효소)이 딸려 온다. 이 저장소에서 이미
#   같은 종류의 사고로 17,489행을 잘못 모은 적이 있다. 그래서 수용체 족은
#   번호까지 붙여 적는다.
FAM = [("오피오이드 수용체", ("OPRM", "OPRD", "OPRK", "OPRL")),
       ("GABA 수용체", ("GABRA", "GABRB", "GABRD", "GABRE", "GABRG",
                      "GABRP", "GABRQ", "GABRR", "GABBR")),
       ("세로토닌 수용체", tuple(f"HTR{i}" for i in range(1, 8))),
       ("도파민 수용체", tuple(f"DRD{i}" for i in range(1, 6))),
       ("글루탐산 수용체", ("GRIN", "GRIA", "GRIK", "GRM")),
       ("아세틸콜린 수용체", ("CHRN", "CHRM")),
       ("신경전달물질 수송체", ("SLC6A", "SLC18A"))]
rec = []
for fam, pre in FAM:
    for gid, s in sorted(sym.items(), key=lambda kv: kv[1]):
        if not s.startswith(pre):
            continue
        o = sum(1 for c in OP if gid in gset[c])
        d = sum(1 for c in SE if gid in gset[c])
        if o or d:
            rec.append({"family": fam, "gene_id": gid, "gene_symbol": s,
                        "n_opioid": o, "n_sedative": d,
                        "shared": int(bool(o and d))})
with io.open(EXP / "table_receptors.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rec[0].keys()))
    w.writeheader(); w.writerows(rec)

shared_rec = [r for r in rec if r["shared"]]
print(f"수용체·수송체 유전자 {len(rec)}개가 축 물질에 기록되어 있다.")
print(f"  오피오이드에만 {sum(1 for r in rec if r['n_opioid'] and not r['n_sedative'])}개")
print(f"  진정제에만     {sum(1 for r in rec if r['n_sedative'] and not r['n_opioid'])}개")
print(f"  양쪽 모두      {len(shared_rec)}개"
      + (f" — {[r['gene_symbol'] for r in shared_rec]}" if shared_rec else "  ← 교집합 없음"))

# ---- 2. 유전자 -> KEGG 경로 ---------------------------------------------------------
g2p = collections.defaultdict(set)
for r in read(COV / "kegg_gene_pathway.csv"):
    g2p[r["gene_id"]].add(r["pathway_id"])
pname = {r["pathway_id"]: r["pathway_name"] for r in read(COV / "kegg_pathway_names.csv")}

pset = {c: set().union(*[g2p[g] for g in gs if g in g2p]) if any(g in g2p for g in gs)
        else set() for c, gs in gset.items()}
mapped = sum(1 for g in sym if g in g2p)
print(f"\n사람 유전자 {len(sym)}개 중 KEGG 경로가 붙은 것 {mapped}개 "
      f"({mapped/len(sym)*100:.1f}%)")
print(f"경로를 1개 이상 갖는 축 물질 {sum(1 for c in pset if pset[c])}종")

pcount = collections.Counter()
for c, ps in pset.items():
    for p in ps:
        pcount[p] += 1
# 동점 처리를 못박는다. most_common() 의 동점 순서는 pcount 에 키가 들어간 순서를
# 따르고, 그 순서는 set 을 돌며 세기 때문에 파이썬의 문자열 해시 무작위화에 따라
# 실행마다 달라진다. 24위 경계에서 동점이 생기면 허브 목록이 실행마다 바뀌고,
# 산출 CSV 도 따라 바뀐다 (재현성 결함). 횟수 내림차순 · 경로 ID 오름차순으로 고정한다.
rank_p = sorted(pcount.items(), key=lambda kv: (-kv[1], kv[0]))
hub_p = {p for p, _ in rank_p[:N_HUB_PATH]}
with io.open(EXP / "table_pathway_nodes.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["pathway_id", "pathway_name", "n_compounds",
                                      "n_opioid", "n_sedative", "is_hub"])
    w.writeheader()
    for p, n in rank_p:
        w.writerow({"pathway_id": p, "pathway_name": pname.get(p, "?"),
                    "n_compounds": n,
                    "n_opioid": sum(1 for c in OP if p in pset.get(c, ())),
                    "n_sedative": sum(1 for c in SE if p in pset.get(c, ())),
                    "is_hub": int(p in hub_p)})

# ---- 3. 쌍마다 세 층위 --------------------------------------------------------------
pairs = read(EXP / "table_grid_pairs.csv")
out, n_gene, n_path, n_dis = [], 0, 0, 0
n_path_nohub, n_path_no_gene, n_04080 = 0, 0, 0
for p in pairs:
    a, b = p["opioid_id"], p["sedative_id"]
    sp = pset.get(a, set()) & pset.get(b, set())
    sp_nh = sp - hub_p
    g = int(p["shared_genes"]) > 0
    d = int(p["shared_disease"]) > 0
    ua = pset.get(a, set()) | pset.get(b, set())
    n_gene += g; n_dis += d
    n_path += bool(sp); n_path_nohub += bool(sp_nh)
    if sp and not g:
        n_path_no_gene += 1
    if "hsa04080" in sp:
        n_04080 += 1
    out.append({
        "opioid": p["opioid"], "sedative": p["sedative"],
        "paths_a": len(pset.get(a, set())), "paths_b": len(pset.get(b, set())),
        "shared_paths": len(sp), "shared_paths_nonhub": len(sp_nh),
        "jaccard_path": round(len(sp) / len(ua), 4) if ua else 0.0,
        "shares_hsa04080": int("hsa04080" in sp),
        "shared_genes": p["shared_genes"], "shared_disease": p["shared_disease"],
        "shared_path_names": ";".join(sorted(pname.get(x, x) for x in sp_nh)[:12]),
    })
with io.open(EXP / "table_pathway_pairs.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
    w.writeheader(); w.writerows(out)

N = len(pairs)
print(f"\n=== 세 층위, 같은 {N:,}쌍 ===")
print(f"  유전자 층위  공통 노드 있는 쌍 {n_gene:>5}  {n_gene/N*100:>5.1f}%")
print(f"  경로 층위    공통 노드 있는 쌍 {n_path:>5}  {n_path/N*100:>5.1f}%"
      f"   (허브 24개 제외 시 {n_path_nohub}, {n_path_nohub/N*100:.1f}%)")
print(f"  결과 층위    공통 노드 있는 쌍 {n_dis:>5}  {n_dis/N*100:>5.1f}%")
print(f"\n공통 유전자가 없는데 공통 경로는 있는 쌍: {n_path_no_gene}쌍")
print(f"  → 경로 층위가 유전자 층위보다 더 보는 양")
print(f"hsa04080 Neuroactive ligand-receptor interaction 을 공유하는 쌍: {n_04080}쌍")

print(f"\n=== 축 물질이 가장 많이 닿는 경로 상위 12 ===")
for p, n in rank_p[:12]:
    o = sum(1 for c in OP if p in pset.get(c, ()))
    d = sum(1 for c in SE if p in pset.get(c, ()))
    print(f"  {p}  {pname.get(p,'?')[:46]:<46} 물질 {n:>2} (오피오이드 {o}, 진정제 {d})")

# ---- 그림 1. 수용체가 갈린다 ---------------------------------------------------------
top = sorted([r for r in rec if r["n_opioid"] or r["n_sedative"]],
             key=lambda r: -(r["n_opioid"] + r["n_sedative"]))[:16]
top = sorted(top, key=lambda r: (r["n_sedative"] - r["n_opioid"]))
fig, ax = plt.subplots(figsize=(9.6, 6.4))
y = range(len(top))
#   보고서 본문은 영문 전용이다. 그림 안의 글자도 영문이어야 한 그림 안에서
#   언어가 갈리지 않는다. 주석과 print 는 한국어로 둔다 — 그건 보고서가 아니다.
ax.barh(list(y), [-r["n_opioid"] for r in top], color=BLUE, height=0.62,
        label="Opioids")
ax.barh(list(y), [r["n_sedative"] for r in top], color=ORANGE, height=0.62,
        label="Sedatives")
for i, r in enumerate(top):
    if r["n_opioid"]:
        ax.text(-r["n_opioid"] - 0.18, i, str(r["n_opioid"]), ha="right",
                va="center", fontsize=8.6, color=INK)
    if r["n_sedative"]:
        ax.text(r["n_sedative"] + 0.18, i, str(r["n_sedative"]), ha="left",
                va="center", fontsize=8.6, color=INK)
ax.set_yticks(list(y))
ax.set_yticklabels([r["gene_symbol"] for r in top], fontsize=9, color=INK)
ax.axvline(0, color=INK, lw=1.0)
mx = max(max(r["n_opioid"] for r in top), max(r["n_sedative"] for r in top)) + 1.6
ax.set_xlim(-mx, mx)
ax.set_xticks([])
for s in ("top", "right", "bottom", "left"):
    ax.spines[s].set_visible(False)
ax.legend(frameon=False, fontsize=9, labelcolor=INK2, loc="lower right",
          ncol=2, bbox_to_anchor=(1.0, -0.085))
# 가운데 선이 경계다. 어느 막대도 선을 넘지 않는다는 것이 이 그림의 전부이므로
# 양쪽에 직접 이름을 붙여 범례를 보지 않고도 읽히게 한다.
ax.text(-mx * 0.52, len(top) - 0.25, "Recorded for opioids only", ha="center",
        fontsize=9.2, color=BLUE, fontweight="semibold")
ax.text(mx * 0.52, len(top) - 0.25, "Recorded for sedatives only", ha="center",
        fontsize=9.2, color=ORANGE, fontweight="semibold")
ax.text(0, 1.165, "The receptors are in the data — they are never shared",
        transform=ax.transAxes, fontsize=12.5, color=INK, fontweight="semibold")
ax.text(0, 1.108,
        "Receptor and transporter genes recorded for the 134 axis compounds. Bar length is the number of\n"
        "compounds carrying that gene. Opioid receptors appear only for opioids, GABA receptors only for\n"
        "sedatives, and the overlap is empty.",
        transform=ax.transAxes, fontsize=9, color=INK2, va="top", linespacing=1.5)
fig.savefig(EXP / "fig_receptor_split.png", dpi=200, bbox_inches="tight",
            facecolor="white")
plt.close(fig)

# ---- 그림 2. 세 층위 ---------------------------------------------------------------
fig, ax = plt.subplots(figsize=(9.6, 5.4))
labs = ["Gene\n(same gene)", "Pathway\n(same KEGG pathway)",
        "Outcome\n(same disease or event)"]
vals = [n_gene / N * 100, n_path / N * 100, n_dis / N * 100]
cols = [BLUE, AQUA, ORANGE]
bars = ax.bar(labs, vals, color=cols, width=0.52)
for b, v, n in zip(bars, vals, [n_gene, n_path, n_dis]):
    ax.text(b.get_x() + b.get_width() / 2, v + 1.1, f"{v:.1f}%\n{n:,} pairs",
            ha="center", fontsize=10, color=INK, linespacing=1.35,
            fontweight="semibold")

# 허브를 빼도 순서가 같은가. 같다면 이 기울기는 흔한 노드가 만든 것이 아니다.
# 유전자 층위에는 허브 개념을 정의하지 않았으므로 값이 같다.
dis_nonhub = sum(1 for p in pairs if int(p["shared_disease_nonhub"]) > 0)
nh_vals = [n_gene / N * 100, n_path_nohub / N * 100, dis_nonhub / N * 100]
for b, v in list(zip(bars, nh_vals))[1:]:    # 유전자 막대는 값이 같아 표시하지 않는다
    x0 = b.get_x() + b.get_width() * 0.08
    ax.plot([x0, x0 + b.get_width() * 0.84], [v, v], color="white", lw=1.8,
            zorder=3)
    ax.text(b.get_x() + b.get_width() / 2, v - 0.62, f"{v:.1f}%", ha="center",
            va="top", fontsize=8.4, color="white", fontweight="semibold",
            zorder=4)
ax.plot([], [], color=INK2, lw=1.8,
        label="After removing the 24 most frequent nodes")
ax.legend(frameon=False, fontsize=8.8, labelcolor=INK2, loc="upper left")
ax.set_ylim(0, max(vals) * 1.34)
print(f"  허브 제외 기울기: 유전자 {nh_vals[0]:.1f}% → 경로 {nh_vals[1]:.1f}% "
      f"→ 결과 {nh_vals[2]:.1f}%  (유전자 층위에는 허브를 정의하지 않았다)")
ax.set_ylabel("Share of pairs with at least one shared node", fontsize=9.5)
ax.grid(axis="y", alpha=0.65); ax.set_axisbelow(True)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.tick_params(axis="x", length=0, labelsize=9.5, colors=INK)
ax.text(0, 1.17, "Where convergence becomes visible", transform=ax.transAxes,
        fontsize=12.5, color=INK, fontweight="semibold")
ax.text(0, 1.108,
        f"73 opioids × 61 sedatives = {N:,} pairs, counted three times under the same rule. The pathway level is derived\n"
        f"from the gene level, so it is the same records on a coarser map rather than an independent observation.\n"
        f"{n_path_no_gene:,} pairs share a pathway while sharing no gene.",
        transform=ax.transAxes, fontsize=9, color=INK2, va="top", linespacing=1.5)
fig.savefig(EXP / "fig_three_levels.png", dpi=200, bbox_inches="tight",
            facecolor="white")
plt.close(fig)
print(f"\n그림: {EXP / 'fig_receptor_split.png'}\n      {EXP / 'fig_three_levels.png'}")
