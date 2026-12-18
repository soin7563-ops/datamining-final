# -*- coding: utf-8 -*-
"""KEGG 조회를 COMPOUND + DRUG 두 데이터베이스로 다시 수행한다.

왜 다시 하는가
--------------
screen_apis.py 의 1차 조회에는 두 가지 결함이 있었다.

1. KEGG COMPOUND 만 조회했다.
   KEGG 는 화학물질을 COMPOUND(C 번호)와 DRUG(D 번호)로 나누어 담는다.
   확인 결과 FENTANYL 은 COMPOUND 에 없고 DRUG 에만 있다 (D00320).
     find/compound/fentanyl -> 21건, 그중 정확히 'Fentanyl' 인 항목 없음
     find/drug/fentanyl     -> D00320 Fentanyl (JAN/USP/INN)
   반면 신종향정신성물질(NPS)은 COMPOUND 에 C22xxx 로 등록되어 있다.
   COMPOUND 만 보면 "신종물질은 수록, 고전 의약품은 미수록"이라는
   실제와 정반대의 결과가 나온다.

2. HTTP 400 으로 실패한 14건을 kegg_id=0 으로 기록했다.
   0 은 '조회 성공, 기록 없음'이고 실패는 FAIL 이다. 둘을 섞으면
   '없음'의 종류를 구분하라는 4주차 교안 규칙을 어기게 된다.
   재확인해 보니 같은 이름이 지금은 HTTP 200 을 돌려주므로
   일시적 실패였다. 그래서 재시도한다.

무엇이 달라지는가
----------------
COMPOUND 와 DRUG 를 각각 별도 컬럼으로 기록한다. 둘은 성격이 다르다.
  COMPOUND  화학 실체. 대사경로(pathway)와 연결된다.
  DRUG      시판 의약품. 표적·대사효소 주석이 붙는다.
근거망에는 DRUG 쪽 주석이 더 쓸모가 있으므로 합치지 않고 나누어 둔다.

사용:  python -I data/coverage/retry_kegg.py
출력:  kegg_lookup.csv (상세)  +  coverage_raw.csv 의 KEGG 컬럼 교체
"""
import csv
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = Path(__file__).resolve().parent
RAW = HERE / "coverage_raw.csv"
OUT = HERE / "kegg_lookup.csv"
LOG = HERE / "query_log.tsv"
UA = {"User-Agent": "coursework-data-collection/1.0"}
RETRIES = 4
PAUSE = 0.34                      # KEGG 권장 3 req/s 이내


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def log(cid, url, status, result):
    with LOG.open("a", encoding="utf-8", newline="") as fh:
        csv.writer(fh, delimiter="\t", lineterminator="\n").writerow(
            [now(), cid, "kegg", url, status, result])


def kegg_safe(s):
    """KEGG REST 는 괄호·쉼표가 있으면 400 을 돌려준다."""
    return " ".join(re.sub(r"[^A-Za-z0-9\- ]", " ", str(s)).split()).lower()


def kegg_norm(s):
    """KEGG 가 돌려준 이름에서 출처 태그를 떼어낸다.

    KEGG DRUG 의 이름에는 약전·상품명 태그가 붙는다.
      'Fentanyl (JAN/USP/INN)'  'Valium (TN)'  'Morphine sulfate (JP19)'
    태그를 떼지 않고 비교하면 시판 의약품이 단 한 건도 일치하지 않는다
    (실제로 320종 중 DRUG 적중이 8건으로 나왔다).

    염·에스터는 떼지 않는다. 'Fentanyl citrate' 는 'fentanyl' 과 다른 항목이
    맞으므로, 구연산염 항목이 기본 물질로 둔갑하지 않도록 둔다.
    """
    return " ".join(re.sub(r"\([^)]*\)", " ", str(s)).split()).lower()


def find(db, name, cid):
    """(lines, status). status 'FAIL' 이면 요청 자체가 실패한 것이다."""
    url = f"https://rest.kegg.jp/find/{db}/" + urllib.parse.quote(name)
    last = ""
    for attempt in range(1, RETRIES + 1):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=40) as r:
                body = r.read().decode("utf-8", "replace")
            lines = [l for l in body.strip().split("\n") if l.strip()]
            log(cid, url, "200", f"{len(lines)}건 (시도 {attempt})")
            return lines, "200"
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}"
        except Exception as e:
            last = type(e).__name__
        time.sleep(PAUSE * attempt * 2)
    log(cid, url, "FAIL", f"{RETRIES}회 실패, 마지막={last}")
    return [], "FAIL"


def lookup(db, cands, cid):
    """부분 일치 검색이므로 반환된 동의어와 정확히 일치하는 항목만 인정한다.

    돌려주는 값: (id, flag, 적중한 질의 이름)
      id    'C22757' / 'D00320'  정확 일치
            0                    조회 성공, 정확 일치 없음
            'FAIL'               요청 실패
    """
    flag, used, any_ok = "no_hit", "", False
    for nm in cands:
        safe = kegg_safe(nm)
        if not safe:
            continue
        lines, st = find(db, safe, cid)
        time.sleep(PAUSE)
        if st == "FAIL":
            flag = "request_failed"
            continue
        any_ok = True
        for l in lines:
            kid, _, names = l.partition("\t")
            if any(kegg_norm(n) == safe for n in names.split(";")):
                return kid.split(":", 1)[-1], "exact", nm
        if lines:
            flag = f"fuzzy_only({len(lines)})"
    if not any_ok and flag == "request_failed":
        return "FAIL", "request_failed", used
    return 0, flag, used


NEW_COLS = ["kegg_cpd_id", "kegg_cpd_flag", "kegg_drug_id", "kegg_drug_flag", "kegg_name"]


def merge(rows, det):
    """coverage_raw.csv 의 KEGG 컬럼을 det 의 값으로 통째로 갈아끼운다.

    이 스크립트는 여러 번 돌릴 수 있어야 한다. 그래서 'kegg' 로 시작하는 컬럼은
    이름이 무엇이든 전부 걷어내고 NEW_COLS 만 다시 넣는다. 이름을 일일이
    열거하면, 한 번 잘못 병합해 생긴 중복 컬럼(kegg_cpd_id.1 등)이 남는다.
    새 컬럼은 원래 KEGG 컬럼이 있던 자리에 넣어 열 순서를 유지한다.
    """
    by_id = {d["compound_id"]: d for d in det}
    fields = list(rows[0].keys())
    is_kegg = lambda f: f.lower().startswith("kegg")
    at = min((i for i, f in enumerate(fields) if is_kegg(f)), default=len(fields))
    fields = [f for f in fields[:at] if not is_kegg(f)] + NEW_COLS \
             + [f for f in fields[at:] if not is_kegg(f)]
    for r in rows:
        d = by_id[r["compound_id"]]
        for k in [k for k in list(r) if is_kegg(k)]:
            r.pop(k, None)
        r["kegg_cpd_id"] = d["kegg_cpd_id"]
        r["kegg_cpd_flag"] = d["kegg_cpd_flag"]
        r["kegg_drug_id"] = d["kegg_drug_id"]
        r["kegg_drug_flag"] = d["kegg_drug_flag"]
        r["kegg_name"] = d["kegg_cpd_name"] or d["kegg_drug_name"]
    with RAW.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"coverage_raw.csv 갱신 — KEGG 컬럼 {len(NEW_COLS)}개, 전체 {len(fields)}열")


def main():
    rows = list(csv.DictReader(RAW.open(encoding="utf-8-sig")))

    # --merge-only : 이미 만들어 둔 kegg_lookup.csv 를 coverage_raw.csv 에
    # 다시 병합하기만 한다. 조회(약 22분)를 되풀이하지 않고 컬럼 구성만 고칠 때 쓴다.
    if "--merge-only" in sys.argv:
        if not OUT.exists():
            sys.exit(f"{OUT.name} 이 없습니다. 먼저 조회부터 하세요.")
        det = list(csv.DictReader(OUT.open(encoding="utf-8-sig")))
        print(f"{OUT.name} 에서 {len(det)}종을 읽어 병합만 수행합니다.")
        merge(rows, det)
        return

    print(f"{len(rows)}종을 KEGG COMPOUND + DRUG 양쪽에서 다시 조회합니다.\n")

    det = []
    t0 = time.time()
    for i, r in enumerate(rows, 1):
        cid = r["compound_id"]
        cands = [c for c in (r.get("name_cand1", ""), r.get("name_cand2", "")) if c]
        cands = list(dict.fromkeys(cands))                 # 중복 제거, 순서 유지
        c_id, c_flag, c_used = lookup("compound", cands, cid)
        d_id, d_flag, d_used = lookup("drug", cands, cid)
        det.append({
            "compound_id": cid, "name_inn": r["name_inn"],
            "name_cand1": r.get("name_cand1", ""), "name_cand2": r.get("name_cand2", ""),
            "kegg_cpd_id": c_id, "kegg_cpd_flag": c_flag, "kegg_cpd_name": c_used,
            "kegg_drug_id": d_id, "kegg_drug_flag": d_flag, "kegg_drug_name": d_used,
            "retrieved_at": now(),
        })
        if i % 20 == 0 or i == len(rows):
            el = (time.time() - t0) / 60
            eta = el / i * (len(rows) - i)
            print(f"  {i:>3}/{len(rows)}  경과 {el:5.1f}분  남은 예상 {eta:5.1f}분  "
                  f"최근={r['name_inn'][:34]}")

    with OUT.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(det[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(det)

    merge(rows, det)

    c_hit = sum(1 for d in det if d["kegg_cpd_id"] not in (0, "0", "FAIL"))
    d_hit = sum(1 for d in det if d["kegg_drug_id"] not in (0, "0", "FAIL"))
    both = sum(1 for d in det if d["kegg_cpd_id"] not in (0, "0", "FAIL")
               and d["kegg_drug_id"] not in (0, "0", "FAIL"))
    either = sum(1 for d in det if d["kegg_cpd_id"] not in (0, "0", "FAIL")
                 or d["kegg_drug_id"] not in (0, "0", "FAIL"))
    fails = sum(1 for d in det if "FAIL" in (d["kegg_cpd_id"], d["kegg_drug_id"]))
    print(f"\nCOMPOUND 적중 {c_hit}  DRUG 적중 {d_hit}  양쪽 {both}  "
          f"한쪽이라도 {either}  요청실패 {fails}")
    print(f"저장: {OUT.name}, coverage_raw.csv 갱신")


if __name__ == "__main__":
    main()
