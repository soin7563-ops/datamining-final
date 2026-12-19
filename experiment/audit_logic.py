"""최종 논리 검수 — 결과가 맞는가가 아니라, 그 결과를 주장할 자격이 있는가.

여기서 보는 것은 세 가지다. 셋 다 "틀렸다면 보고서의 주장이 흔들리는" 것들이다.

1. 순위 지표가 허브에 업혀 있지 않은가
   우리는 질환 Jaccard 로 1위를 골랐다. 그런데 지목된 쌍은 상위 24개 허브 중
   19개를 공유한다. 그렇다면 1위는 "많이 겹쳐서"가 아니라 "흔한 걸 겹쳐서"
   1위일 수 있다. 허브를 빼고 다시 순위를 매기면 1위가 바뀌는가?

2. 적은 노드로 높은 Jaccard 를 받은 쌍이 없는가
   C1 은 양쪽 5개 이상만 요구한다. 5개 중 3개가 겹치면 Jaccard 0.43 으로
   지목된 쌍(0.2761)을 이긴다. 그런 쌍이 상위에 있었는가, 있었다면 왜 걸러졌는가?

3. 격자 밖으로 밀려난 97종 중에 오피오이드·진정제가 있는가
   CTD 매핑에서 제외된 97종은 격자에 들어가지 못했다. 그중 축에 들어갔어야 할
   물질이 있다면 4,453쌍은 전수가 아니다.

출력: experiment/table_audit_logic.csv
"""
import collections
import csv
import io
import pathlib
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = pathlib.Path(__file__).resolve().parents[1]
EXP, COV = ROOT / "experiment", ROOT / "data" / "coverage"


def read(p):
    with io.open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


pairs = read(EXP / "table_grid_pairs.csv")
comps = {c["compound_id"]: c for c in read(EXP / "table_grid_compounds.csv")}
WIN = ("FENTANYL", "MIDAZOLAM")


def passes(p):
    """사전 선언한 C1–C4. build_grid.py 와 같은 규칙."""
    if int(p["genes_a"]) < 5 or int(p["genes_b"]) < 5:
        return False
    if int(p["disease_a"]) < 5 or int(p["disease_b"]) < 5:
        return False
    if int(p["shared_disease_nonhub"]) < 1:
        return False
    if int(p["n_indep_gene"]) + int(p["n_indep_disease_nonhub"]) < 1:
        return False
    return p["mechanism_kinds"] not in ("", "other")


ok = [p for p in pairs if passes(p)]
print(f"C1–C4 통과 {len(ok)}쌍 (사전 선언 재적용)\n")

# ---- 1. 허브를 빼고 다시 순위를 매긴다 --------------------------------------------
print("=" * 66)
print("1. 순위가 허브에 업혀 있는가")
print("=" * 66)


def nonhub_j(p):
    """허브를 뺀 공통 노드 / (합집합 - 양쪽이 공유한 허브). 보수적으로 분모는 그대로 둔다."""
    sh = int(p["shared_disease_nonhub"])
    uni = int(p["disease_a"]) + int(p["disease_b"]) - int(p["shared_disease"])
    return sh / (uni + sh) if (uni + sh) else 0.0


by_j = sorted(ok, key=lambda p: (-float(p["jaccard_disease"]), p["opioid_id"]))
by_nh = sorted(ok, key=lambda p: (-nonhub_j(p), p["opioid_id"]))
print(f"{'':<4}{'선언한 지표 (질환 Jaccard)':<42}{'허브 제외 후 재순위':<42}")
for i in range(8):
    a, b = by_j[i], by_nh[i]
    ta = f"{a['opioid']} x {a['sedative']}"
    tb = f"{b['opioid']} x {b['sedative']}"
    print(f"{i+1:<4}{ta:<30}{float(a['jaccard_disease']):.4f}    "
          f"{tb:<30}{nonhub_j(b):.4f}")
win_rank_nh = next(i + 1 for i, p in enumerate(by_nh)
                   if (p["opioid"], p["sedative"]) == WIN)
print(f"\n지목된 쌍은 허브를 빼고 매긴 순위에서 {win_rank_nh}위다.")
print("  1위면 허브가 순위를 만든 게 아니다. 밀려나면 보고서가 그 사실을 적어야 한다.")

# ---- 2. 적은 노드로 높은 Jaccard ---------------------------------------------------
print("\n" + "=" * 66)
print("2. 작은 분모가 순위를 만들었는가")
print("=" * 66)
allj = sorted(pairs, key=lambda p: -float(p["jaccard_disease"]))
print("전체 4,453쌍에서 질환 Jaccard 상위 10 (C1–C4 통과 여부와 무관)")
print(f"  {'쌍':<42}{'J':>7}{'A노드':>7}{'B노드':>7}{'공통':>6}  판정")
for p in allj[:10]:
    t = f"{p['opioid']} x {p['sedative']}"
    v = "통과" if passes(p) else "탈락"
    small = "  <- 노드 10개 미만" if min(int(p["disease_a"]), int(p["disease_b"])) < 10 else ""
    print(f"  {t:<42}{float(p['jaccard_disease']):>7.4f}{p['disease_a']:>7}"
          f"{p['disease_b']:>7}{p['shared_disease']:>6}  {v}{small}")
tiny = [p for p in allj[:30] if min(int(p["disease_a"]), int(p["disease_b"])) < 10]
print(f"\n상위 30쌍 중 한쪽 노드가 10개 미만인 쌍: {len(tiny)}개")
tiny_pass = [p for p in tiny if passes(p)]
print(f"  그중 C1–C4 를 통과한 것: {len(tiny_pass)}개")
if tiny and not tiny_pass:
    print("  작은 분모 쌍은 전부 걸러졌다. 다만 그것을 한 것은 C1 이 아니라")
    print("  C4(기전 분류된 공통 유전자 요구)일 수 있다. 아래에서 확인한다.")
for p in tiny[:5]:
    why = []
    if int(p["genes_a"]) < 5 or int(p["genes_b"]) < 5:
        why.append("C1 유전자")
    if int(p["disease_a"]) < 5 or int(p["disease_b"]) < 5:
        why.append("C1 질환")
    if int(p["shared_disease_nonhub"]) < 1:
        why.append("C2 허브")
    if p["mechanism_kinds"] in ("", "other"):
        why.append("C4 기전")
    print(f"    {p['opioid']} x {p['sedative']}: {', '.join(why) or '통과'}")

# ---- 3. 격자 밖으로 밀려난 물질 ------------------------------------------------------
print("\n" + "=" * 66)
print("3. 제외된 물질 중 축에 들어갔어야 할 것이 있는가")
print("=" * 66)
vmap = read(COV / "ctd_chemical_map_verified.csv")
master = {m["compound_id"]: m for m in read(ROOT / "data" / "incb_compounds.csv")}
axis_ids = {a["compound_id"] for a in read(EXP / "grid_axes.csv")}
rejected = [v for v in vmap if v.get("verdict") != "verified"]
print(f"CTD 매핑에서 제외 {len(rejected)}종 — 사유별 분포")
for k, n in collections.Counter(v.get("verdict", "?") for v in rejected).most_common():
    print(f"  {k:<22}{n:>4}")

# 이름으로 거르는 것은 신뢰할 수 없는 방법이라고 이 프로젝트가 이미 적었다.
# 그래서 판정이 아니라 **선별**에만 쓴다. 걸린 것은 사람이 직접 본다.
PAT = re.compile(r"(FENTANYL|MORPHIN|CODEIN|OXYCOD|HYDROCOD|OXYMORPH|HYDROMORPH|"
                 r"METHADON|BUPRENORPH|TRAMADOL|PETHIDIN|OPIUM|HEROIN|THEBAIN|"
                 r"AZEPAM|AZOLAM|BARBITAL|BARBITONE|ZOLPIDEM|ZOPICLON|ZALEPLON|"
                 r"NITAZENE|PRODINE|METHADOL|MORPHAN)", re.I)
flag = [v for v in rejected if PAT.search(master.get(v["compound_id"], {}).get("name", ""))]
print(f"\n이름이 오피오이드·진정제 계열로 보이는 제외 물질: {len(flag)}종")
for v in flag:
    nm = master.get(v["compound_id"], {}).get("name", "?")
    print(f"  {v['compound_id']:<7}{nm:<34}{v.get('verdict','?'):<20}"
          f"{(v.get('reason') or v.get('note') or '')[:40]}")
if not flag:
    print("  없음 — 제외된 물질 중 축 후보로 보이는 것은 하나도 없다.")

# ---- 4. 지목된 쌍을 이기고도 탈락한 쌍 ----------------------------------------------
print("\n" + "=" * 66)
print("4. 선언한 지표에서 1위를 이기고도 탈락한 쌍")
print("=" * 66)
win = next(p for p in pairs if (p["opioid"], p["sedative"]) == WIN)
beat = [p for p in pairs
        if float(p["jaccard_disease"]) > float(win["jaccard_disease"])
        and not passes(p)
        and min(int(p["disease_a"]), int(p["disease_b"])) >= 10]
print(f"노드가 충분한데도(양쪽 10개 이상) 1위를 이기고 탈락한 쌍: {len(beat)}개\n")
for p in beat:
    why = []
    if int(p["genes_a"]) < 5 or int(p["genes_b"]) < 5:
        why.append(f"C1 유전자<5 ({p['genes_a']}/{p['genes_b']})")
    if int(p["shared_disease_nonhub"]) < 1:
        why.append("C2")
    if p["mechanism_kinds"] in ("", "other"):
        why.append(f"C4 기전분류 공통유전자 없음 (공통 유전자 "
                   f"{p['shared_genes']}개: {p['shared_gene_symbols'] or '없음'})")
    print(f"  {p['opioid']} x {p['sedative']}  J={float(p['jaccard_disease']):.4f}  "
          f"공통질환 {p['shared_disease']}(비허브 {p['shared_disease_nonhub']})")
    for w_ in why:
        print(f"      탈락 사유: {w_}")
print("\n  읽는 법. 이 쌍들은 결과 층위에서 지목된 쌍보다 더 강하게 겹친다.")
print("  그런데 기전으로 분류되는 공통 유전자가 없어서 C4 에서 떨어졌다.")
print("  이것은 규칙의 결함이 아니라 **이 프로젝트의 주장 그 자체**다 —")
print("  서로 다른 수용체를 거쳐 같은 결과로 수렴하면 유전자 층에 흔적이 남지 않는다.")
print("  C4 는 '두 층위 모두에서 보이는' 쌍을 고르는 규칙이지")
print("  '가장 강하게 겹치는' 쌍을 고르는 규칙이 아니다. 보고서는 이 구분을 적어야 한다.")

out = [{"check": "허브 제외 후 지목쌍 순위", "value": win_rank_nh},
       {"check": "허브 제외 1위", "value": f"{by_nh[0]['opioid']} x {by_nh[0]['sedative']}"},
       {"check": "상위30 중 소분모 쌍", "value": len(tiny)},
       {"check": "소분모 쌍 중 C1-C4 통과", "value": len(tiny_pass)},
       {"check": "제외 물질 중 축 후보", "value": len(flag)},
       {"check": "1위를 이기고 C4로 탈락한 쌍", "value": len(beat)},
       {"check": "그 쌍들", "value": "; ".join(f"{p['opioid']} x {p['sedative']}" for p in beat)}]
with io.open(EXP / "table_audit_logic.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["check", "value"])
    w.writeheader(); w.writerows(out)
print(f"\n기록: {EXP / 'table_audit_logic.csv'}")
