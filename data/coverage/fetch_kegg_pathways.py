"""KEGG 사람 유전자 → 경로 지도를 받아온다.

왜 약물 경로가 아니라 유전자 경로인가
  KEGG 는 약물에도 경로를 붙여 준다. 그런데 펜타닐(D00320)에 붙은 것은
  `map07039 Opioid analgesics`, `map07224 Opioid receptor agonists` 로,
  **생물학적 경로가 아니라 약물 분류표**다. 이것으로 겹침을 세면
  "오피오이드끼리 오피오이드 분류를 공유한다"가 되어 순환논증이다.

  그래서 유전자를 거친다. 물질 → (CTD 사람 유전자) → KEGG 사람 경로.
  서로 다른 수용체를 거쳐 같은 계통에 닿는지를 보려면 이 경로여야 한다.

비용
  KEGG 는 전체 지도를 한 번에 준다. 유전자마다 조회할 필요가 없다 — 2회 호출.

출력
  data/coverage/kegg_gene_pathway.csv   NCBI GeneID, KEGG 경로 ID
  data/coverage/kegg_pathway_names.csv  경로 ID, 이름
"""
import csv
import io
import pathlib
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

OUT = pathlib.Path(__file__).resolve().parent
UA = "coursework-data-collection/1.0"
BASE = "https://rest.kegg.jp"


def get(path, tries=3):
    url = f"{BASE}{path}"
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=120) as r:
                body = r.read().decode("utf-8", "replace")
            print(f"  OK   {url}  ({len(body):,} bytes)")
            return body
        except (urllib.error.URLError, TimeoutError) as e:
            print(f"  재시도 {i+1}/{tries}  {url}  — {e}")
            time.sleep(2.0 * (i + 1))
    raise SystemExit(f"실패: {url}")


print("KEGG 사람 유전자 → 경로 지도 내려받기")
links = get("/link/pathway/hsa")
names = get("/list/pathway/hsa")
stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")

# hsa:1576  path:hsa00980
rows, seen_g, seen_p = [], set(), set()
for line in links.splitlines():
    if not line.strip():
        continue
    a, b = line.split("\t")
    gid, pid = a.split(":", 1)[1], b.split(":", 1)[1]
    # KEGG 는 같은 내용을 hsaNNNNN 과 mapNNNNN 두 벌로 주기도 한다. hsa 만 쓴다.
    if not pid.startswith("hsa"):
        continue
    rows.append({"gene_id": gid, "pathway_id": pid})
    seen_g.add(gid); seen_p.add(pid)

with io.open(OUT / "kegg_gene_pathway.csv", "w", encoding="utf-8-sig",
             newline="") as f:
    w = csv.DictWriter(f, fieldnames=["gene_id", "pathway_id"])
    w.writeheader(); w.writerows(rows)

nrows = []
for line in names.splitlines():
    if not line.strip():
        continue
    pid, nm = line.split("\t", 1)
    pid = pid.split(":", 1)[-1]
    # "Glycolysis / Gluconeogenesis - Homo sapiens (human)" 에서 종 표기를 뗀다.
    nm = nm.split(" - Homo sapiens")[0].strip()
    nrows.append({"pathway_id": pid, "pathway_name": nm, "retrieved_at": stamp})

with io.open(OUT / "kegg_pathway_names.csv", "w", encoding="utf-8-sig",
             newline="") as f:
    w = csv.DictWriter(f, fieldnames=["pathway_id", "pathway_name", "retrieved_at"])
    w.writeheader(); w.writerows(nrows)

print(f"\n유전자–경로 연결 {len(rows):,}건")
print(f"  사람 유전자 {len(seen_g):,}개 · 경로 {len(seen_p):,}개")
print(f"경로 이름 {len(nrows):,}개")
have = {r["pathway_id"] for r in nrows}
miss = seen_p - have
print(f"이름이 없는 경로: {len(miss)}개" + (f" — {sorted(miss)[:5]}" if miss else ""))
k = next((r for r in nrows if r["pathway_id"] == "hsa04080"), None)
print(f"\n확인: hsa04080 = {k['pathway_name'] if k else '없음'}")
print(f"기록: {OUT / 'kegg_gene_pathway.csv'}")
