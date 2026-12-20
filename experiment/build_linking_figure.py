"""3절 그림 — 서로 다른 데이터베이스를 무엇으로 이었는가.

이 그림이 답하는 질문
  데이터베이스마다 같은 물질을 다른 이름, 다른 번호로 부른다. CTD 는
  `MESH:D005283`, PubChem 은 `CID 3345`, KEGG 는 `Fentanyl (JAN/USP/INN)` 이라
  적는다. "연결"이란 **이 레코드와 저 레코드가 같은 것이라고 판정하는 일**이고,
  그 판정의 근거가 식별자다.

  그래서 그림은 **어느 식별자가 어느 두 DB 사이의 다리였는가**를 보여준다.
  살아남은 개수는 그 다리가 얼마나 튼튼했는지를 말해 주는 부차적 정보다.

읽는 법
  화살표 = 연결. 화살표 위의 글자 = 그 연결에 쓴 식별자.
  실선은 식별자로 이은 것, 점선은 식별자가 없어 이름으로 조회한 것.
  ① ② ③ 은 이름만으로 이었다면 벌어졌을 일이며 왼쪽 아래에 적어 두었다.

출력: experiment/fig_linking_method.png
"""
import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = pathlib.Path(__file__).resolve().parents[1] / "experiment"

BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, INK2 = "#191919", "#666666"
AXIS, EMPTY = "#c2c2c2", "#f2f2f2"
RED = "#c0392b"

plt.rcParams.update({
    "font.family": ["Malgun Gothic", "Segoe UI", "DejaVu Sans"],
    "axes.unicode_minus": False,
    "figure.facecolor": "white", "axes.facecolor": "white",
})

fig, ax = plt.subplots(figsize=(13.2, 7.8))
# 영문 제목·부제는 한국어보다 길어 두 줄이 된다. 위를 8 단위 넓혀 ChEMBL 상자와
# 겹치지 않게 한다.
ax.set_xlim(0, 100); ax.set_ylim(-3, 108); ax.axis("off")


def box(x, y, w, h, title, sub, edge=AXIS, fill="white", lw=1.1):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                                boxstyle="round,pad=0.3,rounding_size=1.1",
                                facecolor=fill, edgecolor=edge, linewidth=lw, zorder=3))
    ax.text(x + w / 2, y + h * (0.62 if sub else 0.5), title, ha="center",
            va="center", zorder=4, fontsize=10.2, color=INK, fontweight="semibold")
    if sub:
        ax.text(x + w / 2, y + h * 0.26, sub, ha="center", va="center", zorder=4,
                fontsize=8.8, color=INK2)
    return (x, y, w, h)


def arrow(p0, p1, label, color=BLUE, dashed=False, lpos=0.5, ldy=0.0, mark=""):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=13,
                                 linewidth=1.6, color=color, zorder=2,
                                 linestyle=(0, (4, 2.5)) if dashed else "-",
                                 shrinkA=1, shrinkB=4))
    if not label:
        return
    mx = p0[0] + (p1[0] - p0[0]) * lpos
    my = p0[1] + (p1[1] - p0[1]) * lpos + ldy
    txt = (f"{mark} " if mark else "") + label
    ax.text(mx, my, txt, ha="center", va="center", fontsize=8.7, color=color,
            fontweight="semibold", zorder=6, linespacing=1.4,
            bbox=dict(boxstyle="round,pad=0.3", facecolor="white",
                      edgecolor="white", alpha=0.96))


# ---- 상자 ------------------------------------------------------------------------
src  = box(1.0, 48, 15.5, 12, "INCB control lists", "320 unique compounds",
           edge=INK, lw=1.6, fill=EMPTY)
pub  = box(23.0, 48, 15.5, 12, "PubChem", "320 · CID, InChIKey")
chem = box(53.5, 84, 18.5, 9.5, "ChEMBL", "251")
drug = box(53.5, 72, 18.5, 9.5, "DrugBank", "185")
ctd  = box(53.5, 47, 18.5, 13, "CTD", "223 accepted · 97 rejected")
nmb  = box(53.5, 6, 18.5, 28, "", "", fill="#fbfbfb", lw=0.9)
pgx  = box(81.0, 54, 18.0, 10, "ClinPGx", "73 of 73 genes matched")
mesh = box(81.0, 40, 18.0, 10, "MeSH disease tree", "5,075 / 5,075 resolved")

# ---- 이름으로만 조회한 DB (상자 내부) -------------------------------------------------
ax.text(62.75, 31.0, "No identifier — queried by name", ha="center", fontsize=9.2,
        color=ORANGE, fontweight="semibold", zorder=4)
for i, (nm, n) in enumerate([("KEGG COMPOUND", "180"), ("KEGG DRUG", "165"),
                             ("ClinicalTrials.gov", "115"), ("iLINCS", "22")]):
    y = 26.0 - i * 4.6
    ax.text(55.6, y, nm, fontsize=8.9, color=INK, zorder=4, va="center")
    ax.text(70.0, y, n, fontsize=8.9, color=INK2, ha="right", zorder=4,
            va="center")

# ---- 화살표 ----------------------------------------------------------------------
arrow((16.5, 54), (23.0, 54), "CAS → CID", BLUE, ldy=3.2)

# PubChem 오른쪽 가장자리에서 부채꼴로 나간다 — 라벨이 겹치지 않게 출발 높이를 벌린다.
arrow((38.5, 57.5), (53.5, 88.5), "InChIKey\n(UniChem)", AQUA, lpos=0.46)
arrow((38.5, 56.0), (53.5, 76.5), "", AQUA)
arrow((38.5, 53.0), (53.5, 53.5), "CID → CAS → exact name", BLUE, mark="①", ldy=3.0)
arrow((38.5, 50.5), (53.5, 22.0), "name", ORANGE, dashed=True, lpos=0.52, mark="②")

arrow((72.0, 55.5), (81.0, 59.0), "NCBI GeneID", ORANGE, lpos=0.52)
arrow((72.0, 51.5), (81.0, 45.0), "DiseaseID", ORANGE, lpos=0.52)

# ③ 은 CTD 추출 단계에서 벌어진 일이므로 CTD 상자 모서리에 붙인다.
ax.text(70.3, 57.6, "③", fontsize=11, color=RED, fontweight="bold", zorder=6,
        ha="center", va="center",
        bbox=dict(boxstyle="circle,pad=0.18", facecolor="white",
                  edgecolor=RED, linewidth=0.9))

# ---- 왼쪽 아래: 범례과 주석 ----------------------------------------------------------
ax.add_patch(FancyBboxPatch((1.0, -1.6), 46.5, 39.6,
                            boxstyle="round,pad=0.5,rounding_size=1.1",
                            facecolor="#fcfcfc", edgecolor=AXIS, linewidth=0.9,
                            zorder=1))
ax.plot([3.4, 8.4], [34.4, 34.4], color=BLUE, lw=1.7, zorder=4)
ax.text(9.6, 34.4, "Chemical identifier (CAS, CID)", fontsize=8.9, color=INK2,
        va="center", zorder=4)
ax.plot([3.4, 8.4], [30.6, 30.6], color=AQUA, lw=1.7, zorder=4)
ax.text(9.6, 30.6, "Structure identifier (InChIKey)", fontsize=8.9, color=INK2,
        va="center", zorder=4)
ax.plot([3.4, 8.4], [26.8, 26.8], color=ORANGE, lw=1.7, zorder=4)
ax.text(9.6, 26.8, "Biological entity identifier (GeneID, DiseaseID)", fontsize=8.9,
        color=INK2, va="center", zorder=4)
ax.plot([3.4, 8.4], [23.0, 23.0], color=ORANGE, lw=1.7, linestyle=(0, (4, 2.5)),
        zorder=4)
ax.text(9.6, 23.0, "No identifier — queried by name", fontsize=8.9, color=INK2,
        va="center", zorder=4)

ax.text(3.4, 18.4, "Had we joined on names", fontsize=9.4, color=RED,
        fontweight="semibold", va="center", zorder=4)
for i, (m, t) in enumerate([
        ("①", "CTD's dictionary writes a `MESH:` prefix, its\ninteraction file "
              "does not → 0 matches"),
        ("②", "KEGG DRUG matched 8 compounds until the\npharmacopoeia tag "
              "`(JAN/USP/INN)` was stripped"),
        ("③", "Seven acronym collisions (PMA, DET, DOC …) made\n17,489 false gene "
              "rows, cut by reverse verification")]):
    y = 16.0 - i * 6.4
    ax.text(3.8, y, m, fontsize=9.2, color=RED, fontweight="bold", va="top", zorder=4)
    ax.text(7.4, y, t, fontsize=8.5, color=INK2, va="top", zorder=4, linespacing=1.4)

# ---- 제목 ------------------------------------------------------------------------
ax.text(0, 107.5, "What carried each join — the bridge between databases is an identifier",
        fontsize=13.2, color=INK, fontweight="semibold", va="top")
ax.text(0, 103.0,
        "Every database writes the same substance with a different name and number. A join is a decision that two records denote the same thing,\n"
        "and an identifier is the evidence for that decision. The label on each arrow is the identifier used; the number in each box is how many compounds crossed.",
        fontsize=9, color=INK2, va="top", linespacing=1.55)

fig.savefig(OUT / "fig_linking_method.png", dpi=200, bbox_inches="tight",
            facecolor="white")
print(f"기록: {OUT / 'fig_linking_method.png'}")
