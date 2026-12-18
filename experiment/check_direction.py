"""공통 유전자의 '방향'이 두 물질에서 같은가.

왜 중요한가
  공통 노드 세기는 방향을 보지 않는다. ABCB1 을 양쪽이 공유한다고 해도,
  한쪽은 ABCB1 에 **운반되는 기질**이고 다른 쪽은 ABCB1 **발현을 늘리는 유도제**라면
  이것은 경쟁이 아니다. 유도제가 기질의 배출을 늘려 오히려 노출을 **줄일** 수 있다.
  상승작용 가설과 반대 방향이다.

  5주차 교안의 "발현에 영향"과 "단백질에 결합"을 바꿔 읽지 말라는 경고의 연장이다.
  여기서는 한 걸음 더 나아가 **누가 누구에게 작용하는가**를 본다.

방향 판정
  CTD 의 `Interaction` 문장은 주어로 시작한다.
    "CYP3A4 protein results in increased metabolism of Fentanyl"  → 유전자가 물질에
    "Midazolam results in increased expression of ABCB1 protein"  → 물질이 유전자에
  중첩 문장(`[...]`)은 주어가 제3의 물질이므로 따로 센다.

출력: experiment/table_direction_check.csv
"""
import collections
import csv
import io
import pathlib
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = pathlib.Path(__file__).resolve().parents[1]
COV, EXP = ROOT / "data" / "coverage", ROOT / "experiment"


def read(p):
    with io.open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


axes = {a["compound_id"]: a for a in read(EXP / "grid_axes.csv")
        if a["axis"] in ("opioid", "sedative")}


def direction(text, gene_symbol, chem_name):
    """문장의 주어가 유전자인지 물질인지 본다."""
    t = (text or "").strip()
    if "[" in t:
        return "nested"            # 주어가 제3의 물질일 수 있다
    low = t.lower()
    if low.startswith(gene_symbol.lower()):
        return "gene_acts_on_chemical"     # 물질이 기질·대상
    if chem_name and low.startswith(chem_name.lower()):
        return "chemical_acts_on_gene"     # 물질이 조절자
    return "unclear"


# (물질, 유전자) -> 방향별 행 수
per = collections.defaultdict(collections.Counter)
gsym, gsets = {}, collections.defaultdict(set)
with io.open(COV / "ctd_chem_gene.csv", encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        cid = r["compound_id"]
        if cid not in axes or r["Organism"] != "Homo sapiens":
            continue
        gid = (r["GeneID"] or "").strip()
        if not gid:
            continue
        gsym[gid] = r["GeneSymbol"]
        gsets[cid].add(gid)
        per[(cid, gid)][direction(r["Interaction"], r["GeneSymbol"],
                                  r["ChemicalName"])] += 1


def role(cnt):
    """한 물질-유전자 쌍의 대표 역할. 직접 문장이 하나도 없으면 'nested_only'."""
    sub = cnt.get("gene_acts_on_chemical", 0)
    mod = cnt.get("chemical_acts_on_gene", 0)
    if sub and mod:
        return "both"
    if sub:
        return "substrate"      # 유전자가 물질에 작용 — 물질은 기질·대상
    if mod:
        return "modulator"      # 물질이 유전자에 작용 — 발현·활성 조절
    return "nested_only" if cnt.get("nested") else "unclear"


pairs = read(EXP / "table_grid_pairs.csv")
rows, pair_flag = [], []
for p in pairs:
    a, b = p["opioid_id"], p["sedative_id"]
    shared = gsets.get(a, set()) & gsets.get(b, set())
    if not shared:
        continue
    conc = disc = nested = 0
    detail = []
    for gid in sorted(shared, key=int):
        ra, rb = role(per[(a, gid)]), role(per[(b, gid)])
        if ra == "nested_only" or rb == "nested_only" or "unclear" in (ra, rb):
            verdict, nested = "undetermined", nested + 1
        elif ra == rb or "both" in (ra, rb):
            verdict, conc = "concordant", conc + 1
        else:
            verdict, disc = "discordant", disc + 1
        detail.append(f"{gsym[gid]}:{ra}/{rb}:{verdict}")
        rows.append({
            "opioid": p["opioid"], "sedative": p["sedative"],
            "gene": gsym[gid], "gene_id": gid,
            "opioid_role": ra, "sedative_role": rb, "verdict": verdict,
        })
    pair_flag.append({
        "opioid": p["opioid"], "sedative": p["sedative"],
        "shared_genes": len(shared), "concordant": conc,
        "discordant": disc, "undetermined": nested,
        "detail": ";".join(detail),
    })

with io.open(EXP / "table_direction_check.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(pair_flag[0].keys()))
    w.writeheader(); w.writerows(pair_flag)

v = collections.Counter(r["verdict"] for r in rows)
print(f"공통 유전자를 가진 {len(pair_flag)}쌍, 공통 유전자 사례 {len(rows)}건")
print(f"  방향 일치   {v['concordant']:>4}건 — 둘 다 기질이거나 둘 다 조절자")
print(f"  방향 불일치 {v['discordant']:>4}건 — 한쪽은 기질, 다른 쪽은 조절자")
print(f"  판정 불가   {v['undetermined']:>4}건 — 중첩 문장뿐이라 주어를 알 수 없음")

nd = sum(1 for p in pair_flag if p["discordant"] > 0)
print(f"\n방향이 불일치하는 공통 유전자를 1개 이상 가진 쌍: {nd}쌍 / {len(pair_flag)}쌍")
print("  이런 쌍에서 '공통 노드 1개'는 경쟁이 아니라 한쪽이 다른 쪽의 수송·대사를")
print("  바꾸는 관계다. 세기만 해서는 상승인지 상쇄인지 알 수 없다.")

print("\n=== 불일치 사례 상위 ===")
seen = collections.Counter()
for r in rows:
    if r["verdict"] == "discordant":
        seen[(r["gene"], r["opioid_role"], r["sedative_role"])] += 1
for (g, ra, rb), n in seen.most_common(10):
    print(f"  {g:<10} 오피오이드={ra:<11} 진정제={rb:<11} {n}쌍")

sel = next((p for p in pair_flag if p["opioid"] == "FENTANYL"
            and p["sedative"] == "MIDAZOLAM"), None)
if sel:
    print(f"\n=== 지목된 쌍 FENTANYL × MIDAZOLAM ===")
    for d in sel["detail"].split(";"):
        print(f"  {d}")
    print("  CYP3A4 는 양쪽 다 기질이므로 경쟁이 성립한다.")
    print("  ABCB1 은 비대칭이다 — 미다졸람이 ABCB1 발현을 늘리면 펜타닐 배출이")
    print("  늘어 노출이 오히려 줄 수 있다. 상승작용 가설과 반대 방향이다.")
