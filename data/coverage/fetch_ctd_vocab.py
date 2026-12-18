"""CTD 질환 어휘집에서 MeSH 트리 번호를 받아 온다.

왜 필요한가
  가산점 항목 "정신질환과의 연관성"을 세려면 어떤 질환 노드가 정신질환인지
  판정해야 한다. 질환 **이름에 키워드가 들어가는지**로 판정하면 안 된다.
  이 프로젝트에서 이름 기반 대조는 이미 세 번 틀렸다 (CTD 'MESH:' 접두사,
  KEGG 약전 태그 '(JAN/USP/INN)', CTD 두문자 충돌 7건).

  MeSH 트리 번호는 CTD 가 직접 배포하므로 분류 근거가 우리 밖에 있다.
    F03  Mental Disorders
    C10  Nervous System Diseases
  한 질환이 여러 트리에 속할 수 있다. 그래서 F03 과 C10 을 합산하지 않는다.

받는 것
  https://ctdbase.org/reports/CTD_diseases.csv.gz   (어휘집 전체, 캐시에만 보관)

저장소에 커밋하는 것
  data/coverage/ctd_disease_tree.csv
  — 우리 직접근거 행에 **실제로 등장한** 질환만 추려 낸다.
    공지: "데이터베이스 전체를 다운 받을 수는 없음 / 분석에 필요한만큼"

CTD 이용 약관: 간행물은 CTD 를 인용해야 함 (ctdbase.org/about/legal.jsp).
"""
import csv
import gzip
import hashlib
import io
import pathlib
import sys
import time
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = pathlib.Path(__file__).resolve().parents[2]
CACHE = ROOT / ".cache" / "ctd"
CACHE.mkdir(parents=True, exist_ok=True)
NAME = "CTD_diseases.csv.gz"
URL = "https://ctdbase.org/reports/" + NAME
UA = {"User-Agent": "coursework-data-collection/1.0"}
OUT = ROOT / "data" / "coverage" / "ctd_disease_tree.csv"
CHEM_DISEASE = ROOT / "data" / "coverage" / "ctd_chem_disease.csv"

# ---- 1. 내려받기 (캐시에 있으면 건너뜀) --------------------------------------
dest = CACHE / NAME
if dest.exists():
    print(f"이미 있음: {NAME} ({dest.stat().st_size/1e6:.1f} MB)")
else:
    t0 = time.time()
    tmp = dest.with_suffix(dest.suffix + ".part")
    with urllib.request.urlopen(urllib.request.Request(URL, headers=UA), timeout=120) as r, \
         open(tmp, "wb") as f:
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)
    tmp.replace(dest)
    print(f"받음: {NAME}  {dest.stat().st_size/1e6:.1f} MB  {time.time()-t0:.1f}s")
print(f"  sha256={hashlib.sha256(dest.read_bytes()).hexdigest()}")

# ---- 2. 우리가 실제로 참조하는 질환 ID만 추린다 -------------------------------
if not CHEM_DISEASE.exists():
    sys.exit(f"없음: {CHEM_DISEASE}\n  먼저 extract_ctd.py 를 돌려야 한다.")

wanted = set()
with io.open(CHEM_DISEASE, encoding="utf-8-sig", newline="") as f:
    for row in csv.DictReader(f):
        did = (row.get("DiseaseID") or "").strip()
        if did:
            wanted.add(did)
print(f"\n직접근거 포함 전체 행에서 참조된 질환 ID: {len(wanted):,}개")

# ---- 3. 어휘집을 훑어 트리 번호를 뽑는다 --------------------------------------
# 파일 앞머리는 '#' 주석이고, 마지막 주석 줄이 헤더다. 헤더를 추측하지 않고 찾는다.
FIELDS = ["DiseaseName", "DiseaseID", "AltDiseaseIDs", "Definition", "ParentIDs",
          "TreeNumbers", "ParentTreeNumbers", "Synonyms", "SlimMappings"]

rows, scanned, header = [], 0, None
with gzip.open(dest, "rt", encoding="utf-8", errors="replace", newline="") as f:
    for line in f:
        if line.startswith("#"):
            stripped = line.lstrip("#").strip()
            if stripped.split(",")[0].strip() == "DiseaseName":
                header = next(csv.reader([stripped]))
            continue
        if header is None:
            header = FIELDS          # 주석 헤더를 못 찾으면 공표된 순서를 쓴다
            print("  주의: 주석 헤더를 못 찾아 공표된 컬럼 순서를 사용한다")
        rec = dict(zip(header, next(csv.reader([line]))))
        scanned += 1
        did = (rec.get("DiseaseID") or "").strip()
        if did not in wanted:
            continue
        trees = [t.strip() for t in (rec.get("TreeNumbers") or "").split("|") if t.strip()]
        tops = sorted({t.split(".")[0] for t in trees})
        rows.append({
            "DiseaseID": did,
            "DiseaseName": rec.get("DiseaseName", ""),
            "TreeNumbers": "|".join(trees),
            "top_categories": "|".join(tops),
            # 트리 번호는 여러 개일 수 있고 서로 배타적이지 않다. 플래그를 따로 둔다.
            "is_F03_mental": int(any(t.startswith("F03") for t in trees)),
            "is_C10_nervous": int(any(t.startswith("C10") for t in trees)),
            "SlimMappings": rec.get("SlimMappings", ""),
        })

print(f"어휘집 {scanned:,}행 훑음 → 우리 질환 {len(rows):,}건 확보")

missing = wanted - {r["DiseaseID"] for r in rows}
if missing:
    print(f"!! 어휘집에 없는 질환 ID {len(missing)}개 — 예: {sorted(missing)[:5]}")
    print("   (OMIM 등 MeSH 밖 식별자일 수 있다. 트리 미상으로 남긴다)")

notree = [r for r in rows if not r["TreeNumbers"]]
if notree:
    print(f"   트리 번호가 비어 있는 질환: {len(notree)}건")

rows.sort(key=lambda r: r["DiseaseID"])
with io.open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print(f"\n기록: {OUT}  ({OUT.stat().st_size/1024:.0f} KB)")
print(f"  F03 (정신질환)      {sum(r['is_F03_mental'] for r in rows):,}건")
print(f"  C10 (신경계질환)    {sum(r['is_C10_nervous'] for r in rows):,}건")
print(f"  양쪽 모두          {sum(r['is_F03_mental'] and r['is_C10_nervous'] for r in rows):,}건")
