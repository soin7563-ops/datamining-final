"""CTD 병용(co-treatment) 기록 추출 — 실제로 함께 투여된 조합을 찾는다.

왜 중요한가
  이 과제의 질문은 '두 물질을 함께 쓰면 어떻게 되는가'다.
  공통 노드는 그것을 **추론**하는 방법이고, 병용 기록은 **관찰된 사실**이다.
  추론한 쌍이 관찰 기록으로도 뒷받침되면 훨씬 강한 주장이 된다.

반드시 지킬 것 — 다자 조합을 쌍으로 쪼개지 말 것
  CTD에는 3종 이상을 함께 투여한 기록이 있다. 예:
    [MDMA co-treated with Methamphetamine co-treated with
     4-methylthioamphetamine co-treated with Dextroamphetamine]
  이것을 6개 쌍으로 분해하면 '4-MTA와 MDMA의 병용 기록'이 되어 사실이 왜곡된다.
  그 실험이 보여 주는 것은 4종 혼합물의 효과이지, 두 물질의 효과가 아니다.
  따라서 괄호 안 물질이 정확히 2개인 기록만 '쌍'으로 센다.
  3개 이상은 따로 모아 '다자 조합'으로 보고한다.

출력
  cotreatment_pairs.csv      2종 병용 기록 (쌍 단위 근거)
  cotreatment_multi.csv      3종 이상 동시 투여 기록
  cotreatment_summary.csv    쌍별 집계
"""
import csv
import gzip
import pathlib
import re
import sys
from collections import defaultdict

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = pathlib.Path(__file__).resolve().parents[2]
CACHE, OUT = ROOT / ".cache" / "ctd", ROOT / "data" / "coverage"
norm = lambda s: re.sub(r"[^a-z0-9]", "", str(s).lower())
BRACKET = re.compile(r"\[([^\[\]]*?co-treated with[^\[\]]*?)\]", re.I)
SPLIT = re.compile(r"\s+co-treated with\s+", re.I)


def rows(path):
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as f:
        header, in_fields = None, False
        for line in f:
            if line.startswith("#"):
                t = line.lstrip("#").strip()
                if in_fields and t:
                    header, in_fields = [c.strip() for c in t.split("\t")], False
                elif t.lower().startswith("fields"):
                    in_fields = True
                continue
            if header:
                yield dict(zip(header, line.rstrip("\n").split("\t")))


v = pd.read_csv(OUT / "ctd_chemical_map_verified.csv", dtype=str).fillna("")
ok = v[v["use"].str.lower() == "true"]
byname = {norm(r["ctd_name"]): r["compound_id"] for _, r in ok.iterrows()}
label = dict(zip(ok["compound_id"], ok["name_inn"]))
mesh_ok = set(ok["ctd_mesh_id"])
print(f"대상 물질 {len(byname)}종 (역검증 통과분)\n")

pair_f = open(OUT / "cotreatment_pairs.csv", "w", encoding="utf-8-sig", newline="")
multi_f = open(OUT / "cotreatment_multi.csv", "w", encoding="utf-8-sig", newline="")
PC = ["compound_a", "name_a", "compound_b", "name_b", "GeneSymbol", "GeneID",
      "Organism", "InteractionActions", "PubMedIDs", "Interaction"]
MC = ["compound_ids", "names", "n_chemicals", "members_in_our_list",
      "GeneSymbol", "GeneID", "Organism", "InteractionActions", "PubMedIDs", "Interaction"]
pw = csv.DictWriter(pair_f, fieldnames=PC); pw.writeheader()
mw = csv.DictWriter(multi_f, fieldnames=MC); mw.writeheader()

seen_pair, seen_multi = set(), set()
agg = defaultdict(lambda: {"rows": 0, "genes": set(), "pmids": set(), "orgs": defaultdict(int)})
n_co = n_ours = n_pair = n_multi = 0

for r in rows(CACHE / "CTD_chem_gene_ixns.tsv.gz"):
    txt = r.get("Interaction") or ""
    if "co-treated with" not in txt:
        continue
    n_co += 1
    if r.get("ChemicalID") not in mesh_ok:
        continue
    n_ours += 1

    for seg in BRACKET.findall(txt):
        parts = [p.strip() for p in SPLIT.split(seg) if p.strip()]
        if len(parts) < 2:
            continue
        ids = [byname.get(norm(p)) for p in parts]
        ours = [i for i in ids if i]
        base = {k: r.get(k, "") for k in
                ("GeneSymbol", "GeneID", "Organism", "InteractionActions", "PubMedIDs")}

        if len(parts) == 2:
            if len(ours) == 2 and ours[0] != ours[1]:
                a, b = sorted(ours)
                key = (a, b, base["GeneID"], base["Organism"],
                       base["InteractionActions"], base["PubMedIDs"])
                if key in seen_pair:
                    continue
                seen_pair.add(key)
                pw.writerow({"compound_a": a, "name_a": label.get(a, ""),
                             "compound_b": b, "name_b": label.get(b, ""),
                             **base, "Interaction": txt})
                n_pair += 1
                s = agg[(a, b)]
                s["rows"] += 1
                s["genes"].add(base["GeneID"])
                s["orgs"][base["Organism"]] += 1
                s["pmids"].update(p for p in str(base["PubMedIDs"]).split("|") if p)
        else:
            if len(ours) >= 2:
                key = (tuple(sorted(ours)), base["GeneID"], base["Organism"],
                       base["InteractionActions"], base["PubMedIDs"])
                if key in seen_multi:
                    continue
                seen_multi.add(key)
                mw.writerow({"compound_ids": ";".join(sorted(ours)),
                             "names": ";".join(label.get(i, "") for i in sorted(ours)),
                             "n_chemicals": len(parts),
                             "members_in_our_list": len(ours),
                             **base, "Interaction": txt})
                n_multi += 1

pair_f.close()
multi_f.close()

srows = []
for (a, b), s in agg.items():
    srows.append({"compound_a": a, "name_a": label.get(a, ""),
                  "compound_b": b, "name_b": label.get(b, ""),
                  "n_records": s["rows"], "n_genes": len(s["genes"]),
                  "n_pubmed": len(s["pmids"]),
                  "n_human_records": s["orgs"].get("Homo sapiens", 0),
                  "organisms": ";".join(f"{k}={v}" for k, v in sorted(s["orgs"].items())),
                  "pubmed_ids": ";".join(sorted(s["pmids"]))})
summ = pd.DataFrame(srows).sort_values(["n_pubmed", "n_records"], ascending=False)
summ.to_csv(OUT / "cotreatment_summary.csv", index=False, encoding="utf-8-sig")

print(f"CTD 전체 병용 기록      {n_co:,}행")
print(f"  우리 물질이 주체인 것 {n_ours:,}행")
print(f"  2종 병용 (중복 제거)  {n_pair:,}행  ->  {len(agg)}쌍")
print(f"  3종 이상 동시 투여    {n_multi:,}행")

print("\n=== 2종 병용이 기록된 쌍 ===")
if len(summ):
    print(summ[["name_a", "name_b", "n_records", "n_genes",
                "n_pubmed", "n_human_records", "organisms"]].to_string(index=False))
else:
    print("  없음")

mm = pd.read_csv(OUT / "cotreatment_multi.csv", dtype=str)
if len(mm):
    print("\n=== 3종 이상 조합 (우리 물질 2개 이상 포함) ===")
    gm = (mm.groupby(["names", "n_chemicals"])
            .agg(기록=("GeneID", "size"), 유전자=("GeneID", "nunique"))
            .reset_index().sort_values("기록", ascending=False))
    print(gm.to_string(index=False))
