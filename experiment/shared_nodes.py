"""4단계(예비) — 물질 쌍이 공통으로 건드리는 생물학적 노드를 센다.

이 프로젝트의 판단 지표는 **공통 노드 수**다. 여기서는 연구 대상을 고르기 위한
예비 계산을 한다. 최종 근거표는 대상을 정한 뒤 행마다 검증해 따로 만든다.

세는 규칙
  - 노드는 **사람 유전자**만 센다 (GeneID 기준).
    종을 섞으면 안 된다. 4주차 교안의 PBO-CYP1A1 사례가 닭 데이터였다.
  - 물질 노드는 비교의 주체이므로 세지 않는다 (순환논증 방지).
  - 유전자 이름이 아니라 **GeneID**로 맞춘다. 같은 유전자가 DB마다 다르게 적힌다.

주의 — 이 수치를 그대로 결론에 쓰면 안 되는 이유
  1. 공통 노드 수는 유전자가 많은 물질에 유리하다.
     THC(1,616개)와 페노바르비탈(1,225개)은 아무 관계가 없어도 많이 겹친다.
     그래서 원 개수와 함께 Jaccard 지수도 같이 적는다.
  2. 같은 유전자를 건드려도 **작용의 종류가 다를 수 있다.**
     'A가 CYP3A4 발현을 늘린다'와 'B가 CYP3A4로 대사된다'는 다른 주장이다.
     대상 후보를 고르는 데는 써도, 최종 근거표에서는 작용 유형을 구분해야 한다.
  3. 근거량 자체가 연구량에 좌우된다. 많이 연구된 물질이 많이 겹쳐 보인다.

출력
  experiment/table_pair_shared_nodes.csv   물질 쌍별 공통 노드 수
  experiment/table_compound_nodes.csv      물질별 노드 수 요약
"""
import itertools
import pathlib
import sys

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = pathlib.Path(__file__).resolve().parents[1]
COV, EXP = ROOT / "data" / "coverage", ROOT / "experiment"
MIN_GENES = 5          # 노드가 너무 적으면 겹침을 논할 수 없다

g = pd.read_csv(COV / "ctd_chem_gene.csv", dtype=str)
master = pd.read_csv(ROOT / "data" / "incb_compounds.csv", dtype=str)
name = dict(zip(master["compound_id"], master["name_inn"]))

print(f"CTD 물질-유전자 기록 {len(g):,}행")
human = g[g["Organism"] == "Homo sapiens"].copy()
print(f"  사람 기록만: {len(human):,}행 "
      f"({len(human)/len(g)*100:.1f}%)  — 나머지 종은 제외")
print(f"  등장 종 상위: {g['Organism'].value_counts().head(5).to_dict()}")

human = human[human["GeneID"].notna() & (human["GeneID"] != "")]
sets = human.groupby("compound_id")["GeneID"].apply(set)
sets = sets[sets.map(len) >= MIN_GENES]
print(f"\n사람 유전자 {MIN_GENES}개 이상인 물질: {len(sets)}종")

# ---- 물질별 요약 -------------------------------------------------------------
acts = (human.groupby("compound_id")["InteractionActions"]
        .apply(lambda s: len({a for v in s.dropna() for a in str(v).split("|")})))
pmids = (human.groupby("compound_id")["PubMedIDs"]
         .apply(lambda s: len({p for v in s.dropna() for p in str(v).split("|") if p})))
summary = pd.DataFrame({
    "compound_id": sets.index,
    "name_inn": [name.get(c, "?") for c in sets.index],
    "n_genes_human": [len(sets[c]) for c in sets.index],
    "n_action_types": [int(acts.get(c, 0)) for c in sets.index],
    "n_pubmed": [int(pmids.get(c, 0)) for c in sets.index],
}).sort_values("n_genes_human", ascending=False)
summary.to_csv(EXP / "table_compound_nodes.csv", index=False, encoding="utf-8-sig")

# ---- 쌍별 공통 노드 ----------------------------------------------------------
ids = list(sets.index)
rows = []
for a, b in itertools.combinations(ids, 2):
    sa, sb = sets[a], sets[b]
    inter = sa & sb
    if not inter:
        continue
    union = len(sa | sb)
    rows.append({
        "compound_a": a, "name_a": name.get(a, "?"),
        "compound_b": b, "name_b": name.get(b, "?"),
        "genes_a": len(sa), "genes_b": len(sb),
        "shared_nodes": len(inter),
        "jaccard": round(len(inter) / union, 4),
        "smaller_set_covered": round(len(inter) / min(len(sa), len(sb)), 4),
        "shared_gene_ids": ";".join(sorted(inter, key=lambda x: int(x))[:50]),
    })

pairs = pd.DataFrame(rows).sort_values("shared_nodes", ascending=False)
pairs.to_csv(EXP / "table_pair_shared_nodes.csv", index=False, encoding="utf-8-sig")

print(f"공통 노드가 1개 이상인 물질 쌍: {len(pairs):,}쌍 "
      f"(전체 가능한 쌍 {len(ids)*(len(ids)-1)//2:,}쌍)")

print("\n=== 공통 노드 수 상위 12쌍 (원 개수 기준) ===")
print("  주의: 유전자가 많은 물질끼리 자동으로 높게 나온다")
c = ["name_a", "name_b", "genes_a", "genes_b", "shared_nodes", "jaccard"]
print(pairs[c].head(12).to_string(index=False))

print("\n=== Jaccard 상위 12쌍 (양쪽 다 노드 10개 이상) ===")
print("  크기 편향을 줄인 순위. 실제로 '닮은' 쌍이 올라온다")
sub = pairs[(pairs.genes_a >= 10) & (pairs.genes_b >= 10)]
print(sub.sort_values("jaccard", ascending=False)[c].head(12).to_string(index=False))

print("\n=== 물질별 노드 수 상위 15종 ===")
print(summary.head(15).to_string(index=False))
