"""ClinPGx(구 PharmGKB)에서 변이 수준 약물유전체 자료를 받는다.

왜 받는가
  공지 배점 5의 가산점 항목 "개인별 부작용 차이"에 해당한다. 그리고 곁가지가 아니다.
  격자 분석에서 공통 유전자는 거의 전부 약동학이었다 (CYP3A4 가 128쌍). 같은 조합이라도
  그 효소의 유전형이 사람마다 다르면 노출량이 달라진다. 집단 수준의 '공통 노드'를
  개인 수준으로 내리는 층위가 여기다.

왜 이것으로 DB 를 이을 수 있는가 (배점 2)
  ClinPGx 의 gene 레코드는 외부 식별자를 직접 들고 있다.
    "Comparative Toxicogenomics Database" : 1576
    "NCBI Gene"                           : 1576
  CTD 가 쓰는 GeneID 와 같은 값이다. 즉 **유전자 이름으로 맞추지 않고
  ClinPGx 가 공표한 상호참조로** CTD 와 이을 수 있다. 이 프로젝트에서 이름 대조는
  세 번 실패했으므로, 공표된 상호참조가 있으면 반드시 그쪽을 쓴다.

라벨 규칙 (4주차 교안 체계)
  정수/ID  기록 있음        0  조회했으나 없음
  FAIL     요청 실패        ID?  식별자 미해결

출력 (저장소 커밋)
  data/coverage/clinpgx_annotations.csv  물질 × 변이 × 유전자 × 근거등급
  data/coverage/clinpgx_genes.csv        유전자 ↔ NCBI GeneID ↔ CTD ID 대조표
  data/coverage/clinpgx_guidelines.csv   임상 지침 주석 (CPIC/DPWG 등)
  data/coverage/clinpgx_log.tsv          호출 기록 (재현용)
"""
import csv
import io
import json
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = pathlib.Path(__file__).resolve().parents[2]
COV, EXP = ROOT / "data" / "coverage", ROOT / "experiment"
BASE = "https://api.clinpgx.org/v1/data/"
UA = {"User-Agent": "coursework-data-collection/1.0"}
PAUSE = 0.45

logf = io.open(COV / "clinpgx_log.tsv", "w", encoding="utf-8", newline="")
log = csv.writer(logf, delimiter="\t")
log.writerow(["ts", "label", "endpoint", "status", "n_rows", "seconds"])


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def get(endpoint, params, label):
    url = BASE + endpoint + "?" + urllib.parse.urlencode(params)
    t0 = time.time()
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=45) as r:
            d = json.loads(r.read().decode("utf-8", "replace"))
        rows = d.get("data", []) if isinstance(d, dict) else []
        log.writerow([now(), label, endpoint, 200, len(rows), f"{time.time()-t0:.2f}"])
        return rows, 200
    except urllib.error.HTTPError as e:
        # 404 는 '기록 없음'이다. 요청 실패가 아니다 (6번 교훈).
        log.writerow([now(), label, endpoint, e.code, 0, f"{time.time()-t0:.2f}"])
        return ([], 404) if e.code == 404 else (None, e.code)
    except Exception as e:
        log.writerow([now(), label, endpoint, type(e).__name__, 0, f"{time.time()-t0:.2f}"])
        return None, type(e).__name__
    finally:
        logf.flush()
        time.sleep(PAUSE)


# ---- 대상: 격자 축 물질 중 ClinPGx 항목이 있는 것 ------------------------------
def read(p):
    with io.open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


axes = {a["compound_id"]: a for a in read(EXP / "grid_axes.csv")
        if a["axis"] in ("opioid", "sedative")}
cov = {r["compound_id"]: r for r in read(COV / "coverage_raw.csv")}
targets = [(c, axes[c], cov[c]["clinpgx_id"]) for c in axes
           if c in cov and cov[c]["clinpgx_id"] not in ("0", "FAIL", "", "ID?")]
targets.sort(key=lambda t: (t[1]["axis"], t[1]["name_inn"]))
print(f"격자 축 {len(axes)}종 중 ClinPGx 항목 보유 {len(targets)}종을 조회한다")

# ---- 1. 임상 주석 (변이 수준) --------------------------------------------------
ann_rows, genes_seen = [], {}
for i, (cid, a, pa) in enumerate(targets, 1):
    rows, st = get("clinicalAnnotation",
                   {"relatedChemicals.accessionId": pa, "view": "max"}, cid)
    if rows is None:
        ann_rows.append({"compound_id": cid, "name_inn": a["name_inn"], "axis": a["axis"],
                         "clinpgx_id": pa, "annotation_id": "FAIL", "level": "FAIL",
                         "variant": "", "rsid": "", "gene_symbols": "", "gene_pa_ids": "",
                         "n_allele_phenotypes": 0, "allele_phenotypes": "",
                         "retrieved_at": now()})
        print(f"  [{i:>2}/{len(targets)}] {a['name_inn'][:26]:<28} FAIL {st}")
        continue
    if not rows:
        # 조회는 됐으나 주석이 없다. 0 으로 남긴다 (없음을 한 범주로 뭉개지 않는다).
        ann_rows.append({"compound_id": cid, "name_inn": a["name_inn"], "axis": a["axis"],
                         "clinpgx_id": pa, "annotation_id": 0, "level": 0,
                         "variant": "", "rsid": "", "gene_symbols": "", "gene_pa_ids": "",
                         "n_allele_phenotypes": 0, "allele_phenotypes": "",
                         "retrieved_at": now()})
        print(f"  [{i:>2}/{len(targets)}] {a['name_inn'][:26]:<28} 주석 0건")
        continue
    for r in rows:
        loc = r.get("location") or {}
        gl = loc.get("genes") or []
        for g in gl:
            genes_seen.setdefault(g.get("symbol"), g.get("id"))
        aps = r.get("allelePhenotypes") or []
        ann_rows.append({
            "compound_id": cid, "name_inn": a["name_inn"], "axis": a["axis"],
            "clinpgx_id": pa,
            "annotation_id": r.get("accessionId", ""),
            "level": (r.get("levelOfEvidence") or {}).get("term", ""),
            "variant": loc.get("displayName", ""),
            "rsid": loc.get("rsid", "") or "",
            "gene_symbols": ";".join(g.get("symbol", "") for g in gl),
            "gene_pa_ids": ";".join(str(g.get("id", "")) for g in gl),
            "n_allele_phenotypes": len(aps),
            "allele_phenotypes": " | ".join(
                f"{p.get('allele','')}: {p.get('phenotype','')}" for p in aps),
            "retrieved_at": now(),
        })
    print(f"  [{i:>2}/{len(targets)}] {a['name_inn'][:26]:<28} 주석 {len(rows):>3}건")

with io.open(COV / "clinpgx_annotations.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(ann_rows[0].keys()))
    w.writeheader()
    w.writerows(ann_rows)
real = [r for r in ann_rows if r["annotation_id"] not in (0, "FAIL")]
print(f"\n임상 주석 {len(real):,}건 / 유전자 {len(genes_seen)}종")

# ---- 2. 유전자 상호참조 — CTD 와 잇는 다리 -------------------------------------
grows = []
for i, (sym, pa) in enumerate(sorted(genes_seen.items()), 1):
    if not sym:
        continue
    rows, st = get("gene", {"symbol": sym, "view": "max"}, "gene:" + sym)
    if rows is None:
        grows.append({"gene_symbol": sym, "clinpgx_gene_id": pa, "ncbi_gene_id": "FAIL",
                      "ctd_gene_id": "FAIL", "hgnc_id": "FAIL", "ensembl_id": "FAIL",
                      "is_cpic_gene": "FAIL", "gene_name": "", "retrieved_at": now()})
        continue
    g = rows[0] if rows else {}
    xr = {}
    for x in (g.get("crossReferences") or []):
        xr.setdefault(x.get("resource"), x.get("resourceId"))
    grows.append({
        "gene_symbol": sym,
        "clinpgx_gene_id": pa,
        # CTD 와 ClinPGx 를 잇는 값. 이름이 아니라 ClinPGx 가 공표한 상호참조다.
        "ncbi_gene_id": xr.get("NCBI Gene", 0),
        "ctd_gene_id": xr.get("Comparative Toxicogenomics Database", 0),
        "hgnc_id": xr.get("HGNC", 0),
        "ensembl_id": xr.get("Ensembl", 0),
        "is_cpic_gene": int(bool(g.get("cpicGene"))),
        "gene_name": g.get("name", ""),
        "retrieved_at": now(),
    })

with io.open(COV / "clinpgx_genes.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(grows[0].keys()))
    w.writeheader()
    w.writerows(grows)
ok = [g for g in grows if g["ncbi_gene_id"] not in (0, "FAIL")]
agree = [g for g in ok if str(g["ctd_gene_id"]) == str(g["ncbi_gene_id"])]
print(f"유전자 대조표 {len(grows)}종 — NCBI GeneID 확보 {len(ok)}종, "
      f"CTD 상호참조가 NCBI 와 일치 {len(agree)}종")

# ---- 3. 임상 지침 주석 ---------------------------------------------------------
gu = []
for cid, a, pa in targets:
    rows, st = get("guidelineAnnotation", {"relatedChemicals.accessionId": pa,
                                           "view": "base"}, "guide:" + cid)
    if rows is None:
        gu.append({"compound_id": cid, "name_inn": a["name_inn"], "axis": a["axis"],
                   "guideline_id": "FAIL", "guideline_name": "", "source": "",
                   "retrieved_at": now()})
        continue
    if not rows:
        gu.append({"compound_id": cid, "name_inn": a["name_inn"], "axis": a["axis"],
                   "guideline_id": 0, "guideline_name": "", "source": "",
                   "retrieved_at": now()})
        continue
    for r in rows:
        src = (r.get("source") or {})
        gu.append({"compound_id": cid, "name_inn": a["name_inn"], "axis": a["axis"],
                   "guideline_id": r.get("id", ""), "guideline_name": r.get("name", ""),
                   "source": src if isinstance(src, str) else src.get("term", ""),
                   "retrieved_at": now()})

with io.open(COV / "clinpgx_guidelines.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(gu[0].keys()))
    w.writeheader()
    w.writerows(gu)
print(f"임상 지침 주석 {len([g for g in gu if g['guideline_id'] not in (0,'FAIL')])}건 "
      f"/ 지침을 가진 물질 {len({g['compound_id'] for g in gu if g['guideline_id'] not in (0,'FAIL')})}종")
logf.close()
print("\n출처: ClinPGx (구 PharmGKB), https://www.clinpgx.org — 조회일 " + now()[:10])
