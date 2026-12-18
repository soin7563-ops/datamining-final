"""CID -> PubChem 표준 이름(Title) 해결.

왜 필요한가
  INCB 원문 이름에는 PDF 각주 숫자('2-fluorodeschloroketamine 6'), 괄호 주석,
  쉼표로 묶인 복수 동의어('5F-ADB, 5F-MDMB-PINACA')가 섞여 있다. 320종 중 35종(10.9%).
  이 문자열을 그대로 이름 기반 DB에 넣으면 거짓 0이 나온다.
  문자열을 손으로 추측해 고치는 대신, 안정적 식별자(CID)로 표준 이름을 받아온다.

출력: pubchem_names.csv  (compound_id, cid, name_incb, pubchem_title, query_name, name_differs)
"""
import csv, json, pathlib, sys, time, urllib.error, urllib.request
from datetime import datetime, timezone

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "coverage"
UA = {"User-Agent": "coursework-data-collection/1.0"}
BATCH = 100       # PubChem은 CID를 쉼표로 묶어 한 번에 조회할 수 있다

comp = pd.read_csv(ROOT / "data" / "incb_compounds.csv", dtype=str)
cids = [c for c in comp["cid"].tolist() if c and str(c) != "nan"]
print(f"대상 {len(cids)} CID, {((len(cids)-1)//BATCH)+1}회 호출로 조회")

titles = {}
for i in range(0, len(cids), BATCH):
    chunk = cids[i:i + BATCH]
    url = ("https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/"
           + ",".join(chunk) + "/property/Title/JSON")
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                data = json.loads(r.read().decode("utf-8", "replace"))
            for p in data["PropertyTable"]["Properties"]:
                titles[str(p["CID"])] = p.get("Title", "")
            print(f"  배치 {i//BATCH+1}: {len(chunk)}건 조회, 누적 {len(titles)}")
            break
        except Exception as e:
            print(f"  배치 {i//BATCH+1} 시도 {attempt+1} 실패: {type(e).__name__}")
            time.sleep(3 * (attempt + 1))
    time.sleep(0.5)


def clean(s):
    """PubChem Title이 없을 때만 쓰는 보조 정제: 각주 숫자·괄호·복수 동의어 제거."""
    import re
    s = str(s).strip()
    s = re.sub(r"\([^)]*\)", " ", s)          # 괄호 주석 제거
    s = s.split(",")[0]                        # 쉼표 앞 첫 이름만
    s = re.sub(r"(?<=[A-Za-z])\s*\d{1,2}$", "", s.strip())   # 끝 각주 숫자 제거
    return " ".join(s.split())


rows = []
stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
for _, r in comp.iterrows():
    t = titles.get(str(r["cid"]), "")
    q = t if t else clean(r["name_inn"])
    rows.append({
        "compound_id": r["compound_id"], "cid": r["cid"],
        "name_incb": r["name_inn"], "pubchem_title": t or "",
        "query_name": q.lower(),
        "query_name_source": "pubchem_title" if t else "incb_cleaned",
        "name_differs": str(t).strip().lower() != str(r["name_inn"]).strip().lower(),
        "retrieved_at": stamp,
    })

with open(OUT / "pubchem_names.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

df = pd.DataFrame(rows)
print(f"\n저장: {OUT/'pubchem_names.csv'}  {len(df)}행")
print("  이름 출처:", df["query_name_source"].value_counts().to_dict())
print(f"  INCB 이름과 다른 경우: {int(df['name_differs'].sum())}종")
print("\n  바뀐 예시 15건:")
for _, r in df[df["name_differs"]].head(15).iterrows():
    print(f"    {r['compound_id']}  {r['name_incb'][:42]:<42} -> {r['pubchem_title'][:40]}")
