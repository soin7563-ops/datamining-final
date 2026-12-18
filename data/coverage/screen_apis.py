"""1차 커버리지 전수 스크린 — INCB 고유 화합물 320종 × DB 6종 (API 기반).

목적
  어느 물질이 어느 DB에 실제 기록을 갖는지 세어, 연구 대상 선정의 근거표를 만든다.
  이 표가 보고서 1절(사용한 데이터베이스에서 추출한 정보)의 재료가 된다.

조회 방식
  CID 기반 (신뢰도 높음)   PubChem 어세이, UniChem -> ChEMBL/DrugBank
  이름 기반 (모호함 있음)  ClinicalTrials.gov, KEGG, iLINCS, ClinPGx
      이름은 후보를 순서대로 시도하고, 적중한 이름을 함께 기록한다.
        후보1 INCB 원문 이름을 정제한 것 (각주 숫자·괄호 주석·복수 동의어 제거)
        후보2 PubChem Title (CID로 받아온 표준 이름)
      어느 한쪽이 항상 낫지 않다. 예: '3-MMC'는 후보2가, '25B-NBOMe'는 후보1이 맞다.

라벨 규칙 (4주차 교안 체계)
  정수 / ID   조회 성공, 레코드 있음
  0           조회 성공, 레코드 없음   <- '효과 없음'이나 'DB 미등록'이 아니다
  ID?         식별자를 해결하지 못함
  FAIL        요청 실패 (사유는 query_log.tsv)

출력
  coverage_raw.csv   화합물 1행
  query_log.tsv      API 호출 1행 (시각·URL·상태 — 추적용)

실행: python data/coverage/screen_apis.py     (중단 후 재실행하면 이어서 진행)
선행: python data/coverage/resolve_names.py   (pubchem_names.csv 생성)
"""
import csv, json, pathlib, re, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "coverage"
RAW, LOG = OUT / "coverage_raw.csv", OUT / "query_log.tsv"
UA = {"User-Agent": "coursework-data-collection/1.0"}
PAUSE = 0.25          # PubChem 5 req/s 제한 준수
RETRIES = 3

FIELDS = ["compound_id", "name_inn", "cid", "inchikey",
          "name_cand1", "name_cand2",
          "pubchem_aids_total", "pubchem_aids_active", "chembl_id", "drugbank_id",
          "clinicaltrials_n", "clinicaltrials_name",
          "kegg_cpd_id", "kegg_cpd_flag", "kegg_drug_id", "kegg_drug_flag", "kegg_name",
          "ilincs_n", "ilincs_name",
          "clinpgx_id", "clinpgx_name",
          "retrieved_at"]


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def clean_incb(s):
    s = str(s).strip()
    s = re.sub(r"\([^)]*\)", " ", s)                       # 괄호 주석
    s = s.split(",")[0]                                     # 쉼표 앞 첫 이름
    s = re.sub(r"(?<=[A-Za-z])\s*\d{1,2}$", "", s.strip())  # 끝 각주 숫자
    return " ".join(s.split()).lower()


def kegg_safe(s):
    """KEGG REST는 괄호·쉼표가 있으면 400을 돌려준다."""
    return " ".join(re.sub(r"[^A-Za-z0-9\- ]", " ", s).split()).lower()


def kegg_norm(s):
    """KEGG가 돌려준 이름에서 약전·상품명 태그를 떼어낸다.

    'Fentanyl (JAN/USP/INN)' -> 'fentanyl',  'Valium (TN)' -> 'valium'
    태그를 떼지 않고 비교하면 시판 의약품이 한 건도 일치하지 않는다
    (실제로 320종 중 DRUG 적중이 8건으로 나왔다).
    염·에스터는 떼지 않는다 — 'Fentanyl citrate'는 다른 항목이 맞다.
    """
    return " ".join(re.sub(r"\([^)]*\)", " ", str(s)).split()).lower()


logf = open(LOG, "a", encoding="utf-8", newline="")
logw = csv.writer(logf, delimiter="\t")
if LOG.stat().st_size == 0:
    logw.writerow(["retrieved_at", "compound_id", "db", "url", "status", "result"])


def fetch(url, label, db, data=None):
    """(본문, 상태). 404는 예외가 아니라 상태로 돌려준다. 일시 오류는 재시도."""
    for attempt in range(RETRIES):
        time.sleep(PAUSE)
        try:
            hdr = dict(UA)
            if data is not None:
                hdr.update({"Content-Type": "application/json",
                            "Accept": "application/json"})
            req = urllib.request.Request(url, data=data, headers=hdr,
                                         method="POST" if data else "GET")
            with urllib.request.urlopen(req, timeout=30) as r:
                body = r.read().decode("utf-8", "replace")
            logw.writerow([now(), label, db, url, r.status, len(body)])
            return body, r.status
        except urllib.error.HTTPError as e:
            logw.writerow([now(), label, db, url, e.code, e.reason])
            if e.code in (404, 400):          # 재시도해도 같음
                return None, e.code
            if attempt == RETRIES - 1:
                return None, e.code
            time.sleep(2 * (attempt + 1))
        except Exception as e:
            logw.writerow([now(), label, db, url, "ERR", f"{type(e).__name__}: {e}"])
            if attempt == RETRIES - 1:
                return None, "ERR"
            time.sleep(2 * (attempt + 1))
    return None, "ERR"


# ---- CID 기반 -----------------------------------------------------------------
def pubchem_aids(cid, label, active=False):
    if not cid or pd.isna(cid):
        return "ID?"
    url = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{cid}/aids/TXT"
    if active:
        url += "?aids_type=active"
    body, st = fetch(url, label, "pubchem_active" if active else "pubchem_all")
    if st == 404:
        return 0                                  # CID 유효 확인됨: 어세이 없음
    return "FAIL" if body is None else len([x for x in body.split() if x.strip()])


def unichem(ikey, label):
    """UniChem v1 (POST). 구형 rest/inchikey 는 평균 9.6초로 느려 쓰지 않는다 (v1은 1.3초)."""
    if not ikey or pd.isna(ikey):
        return "ID?", "ID?"
    body, st = fetch("https://www.ebi.ac.uk/unichem/api/v1/compounds", label, "unichem",
                     data=json.dumps({"type": "inchikey", "compound": str(ikey)}).encode())
    if st == 404:
        return 0, 0
    if body is None:
        return "FAIL", "FAIL"
    try:
        comps = json.loads(body).get("compounds") or []
        srcs = comps[0].get("sources", []) if comps else []
    except Exception:
        return "FAIL", "FAIL"
    pick = lambda short: next((s["compoundId"] for s in srcs
                               if s.get("shortName") == short), 0)
    return pick("chembl"), pick("drugbank")


# ---- 이름 기반 (후보 순차 시도) -------------------------------------------------
def try_names(cands, label, fn):
    """후보 이름을 순서대로 시도. 첫 유효 결과와 그 이름을 반환."""
    last, lastname = 0, cands[0] if cands else ""
    for nm in cands:
        if not nm:
            continue
        val = fn(nm, label)
        if val == "FAIL":
            last, lastname = "FAIL", nm
            continue
        if val not in (0, "0", None, ""):
            return val, nm
        last, lastname = 0, nm
    return last, lastname


def _ct(name, label):
    url = ("https://clinicaltrials.gov/api/v2/studies?countTotal=true&pageSize=1"
           "&query.intr=" + urllib.parse.quote(name))
    body, _ = fetch(url, label, "clinicaltrials")
    if body is None:
        return "FAIL"
    try:
        return json.loads(body).get("totalCount", "FAIL")
    except Exception:
        return "FAIL"


def _ilincs(name, label):
    q = json.dumps({"where": {"compound": name}, "limit": 1000})
    body, _ = fetch("https://www.ilincs.org/api/SignatureMeta?filter=" + urllib.parse.quote(q),
                    label, "ilincs")
    if body is None:
        return "FAIL"
    try:
        return len(json.loads(body))
    except Exception:
        return "FAIL"


def _clinpgx(name, label):
    body, st = fetch("https://api.clinpgx.org/v1/data/chemical?view=base&name="
                     + urllib.parse.quote(name), label, "clinpgx")
    if st == 404:
        return 0
    if body is None:
        return "FAIL"
    try:
        d = json.loads(body).get("data", [])
        return d[0]["id"] if d else 0
    except Exception:
        return "FAIL"


def kegg_lookup(db, cands, label):
    """KEGG 의 한 데이터베이스(compound 또는 drug)에서 이름으로 찾는다.

    KEGG 는 화학물질을 두 곳에 나누어 담는다. 한쪽만 보면 안 된다.
      COMPOUND (C번호)  화학 실체. 대사경로와 연결된다. 신종향정신성물질이 여기 있다.
      DRUG     (D번호)  시판 의약품. 표적·대사효소 주석이 붙는다.
    예: FENTANYL 은 COMPOUND 에 없고 DRUG 에만 있다 (D00320).
        find/compound/fentanyl 은 21건을 돌려주지만 정확히 'Fentanyl' 인 항목이 없다.

    find 는 부분 일치 검색이므로, 돌려받은 동의어 중 질의와 정확히
    일치하는 것이 있을 때만 인정한다 (Alfentanil 이 fentanyl 로 잡히는 것을 막는다).

    돌려주는 값 (4주차 교안 라벨 체계)
      'C22757'/'D00320'  정확 일치
      0                  조회 성공, 정확 일치 없음
      'FAIL'             요청 실패 -- 0 으로 적으면 '기록 없음'과 구분되지 않는다
    """
    flag, used, any_ok = "no_hit", "", False
    for nm in cands:
        safe = kegg_safe(nm)
        if not safe:
            continue
        body, st = fetch(f"https://rest.kegg.jp/find/{db}/" + urllib.parse.quote(safe),
                         label, "kegg")
        if body is None:
            flag = f"FAIL({st})"
            continue
        any_ok = True
        used = safe
        lines = [l for l in body.splitlines() if l.strip()]
        if not lines:
            flag = "no_hit"
            continue
        for l in lines:
            kid, _, names = l.partition("\t")
            if any(kegg_norm(n) == safe for n in names.split(";")):
                return kid.split(":", 1)[-1], "exact", safe
        flag = f"fuzzy_only({len(lines)})"
    # 모든 후보에서 요청이 실패했다면 '기록 없음'이 아니라 '확인 못 함'이다
    if not any_ok and flag.startswith("FAIL"):
        return "FAIL", flag, used
    return 0, flag, used


# ---- 실행 ---------------------------------------------------------------------
comp = pd.read_csv(ROOT / "data" / "incb_compounds.csv", dtype=str)
names = pd.read_csv(OUT / "pubchem_names.csv", dtype=str).set_index("compound_id")

done = set()
if RAW.exists() and RAW.stat().st_size > 0:
    done = set(pd.read_csv(RAW, dtype=str)["compound_id"])
    print(f"이미 처리된 {len(done)}종은 건너뜁니다.")

newfile = not RAW.exists() or RAW.stat().st_size == 0
rawf = open(RAW, "a", encoding="utf-8-sig", newline="")
raww = csv.DictWriter(rawf, fieldnames=FIELDS)
if newfile:
    raww.writeheader()

todo = [r for _, r in comp.iterrows() if r["compound_id"] not in done]
print(f"대상 {len(todo)}종  시작 {now()}")
t0 = time.time()

for i, r in enumerate(todo, 1):
    label = r["compound_id"]
    c1 = clean_incb(r["name_inn"])
    c2 = str(names.loc[label, "pubchem_title"]).strip().lower() if label in names.index else ""
    cands = [c1] + ([c2] if c2 and c2 != c1 and c2 != "nan" else [])

    chembl, drugbank = unichem(r["inchikey"], label)
    kc_id, kc_flag, kc_nm = kegg_lookup("compound", cands, label)
    kd_id, kd_flag, kd_nm = kegg_lookup("drug", cands, label)
    ct_n, ct_nm = try_names(cands, label, _ct)
    il_n, il_nm = try_names(cands, label, _ilincs)
    pg_id, pg_nm = try_names(cands, label, _clinpgx)

    raww.writerow({
        "compound_id": label, "name_inn": r["name_inn"], "cid": r["cid"],
        "inchikey": r["inchikey"], "name_cand1": c1, "name_cand2": c2,
        "pubchem_aids_total": pubchem_aids(r["cid"], label),
        "pubchem_aids_active": pubchem_aids(r["cid"], label, active=True),
        "chembl_id": chembl, "drugbank_id": drugbank,
        "clinicaltrials_n": ct_n, "clinicaltrials_name": ct_nm,
        "kegg_cpd_id": kc_id, "kegg_cpd_flag": kc_flag,
        "kegg_drug_id": kd_id, "kegg_drug_flag": kd_flag,
        "kegg_name": kc_nm or kd_nm,
        "ilincs_n": il_n, "ilincs_name": il_nm,
        "clinpgx_id": pg_id, "clinpgx_name": pg_nm,
        "retrieved_at": now(),
    })
    rawf.flush()
    logf.flush()
    if i % 10 == 0 or i == len(todo):
        el = time.time() - t0
        print(f"  {i:>3}/{len(todo)}  경과 {el/60:5.1f}분  "
              f"남은 예상 {el/i*(len(todo)-i)/60:5.1f}분  최근={str(r['name_inn'])[:30]}")

rawf.close()
logf.close()
print(f"\n완료 {now()}  총 {(time.time()-t0)/60:.1f}분")
