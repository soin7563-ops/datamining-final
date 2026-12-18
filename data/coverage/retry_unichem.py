# -*- coding: utf-8 -*-
"""UniChem 조회에 실패(FAIL)한 화합물만 다시 조회한다.

screen_apis.py 는 3회 재시도 후에도 응답이 없으면 FAIL 을 기록한다.
FAIL 은 '기록 없음(0)' 과 다른 상태이므로 0 으로 바꿔 적으면 안 되고,
재시도해서 결론을 내거나 FAIL 인 채로 보고해야 한다.

사용:  python -I data/coverage/retry_unichem.py
"""
import csv
import json
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = Path(__file__).resolve().parent
RAW = HERE / "coverage_raw.csv"
LOG = HERE / "query_log.tsv"
UA = "coursework-data-collection/1.0"
URL = "https://www.ebi.ac.uk/unichem/api/v1/compounds"
RETRIES = 5
PAUSE = 1.0


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def log(cid, status, result):
    with LOG.open("a", encoding="utf-8", newline="") as fh:
        csv.writer(fh, delimiter="\t", lineterminator="\n").writerow(
            [now(), cid, "unichem", URL, status, result]
        )


def unichem(ikey, cid):
    """(chembl, drugbank) 또는 ('FAIL','FAIL') 을 돌려준다."""
    body = json.dumps({"type": "inchikey", "compound": str(ikey)}).encode()
    last = ""
    for attempt in range(1, RETRIES + 1):
        req = urllib.request.Request(
            URL, data=body,
            headers={"User-Agent": UA, "Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                payload = json.loads(r.read().decode("utf-8", "replace"))
            srcs = payload.get("compounds", [{}])[0].get("sources", [])
            pick = lambda s: next(
                (x["compoundId"] for x in srcs if x.get("shortName") == s), "0"
            )
            cb, db = pick("chembl"), pick("drugbank")
            log(cid, "200", f"chembl={cb} drugbank={db} (시도 {attempt})")
            return cb, db
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}"
            # 404 는 '해당 InChIKey 가 UniChem 에 없음' 이므로 재시도할 필요가 없다
            if e.code == 404:
                log(cid, "404", "UniChem 에 해당 InChIKey 없음 -> 0")
                return "0", "0"
        except Exception as e:                      # 타임아웃·연결 끊김 등
            last = type(e).__name__
        time.sleep(PAUSE * attempt)                 # 선형 백오프
    log(cid, "FAIL", f"{RETRIES}회 실패, 마지막={last}")
    return "FAIL", "FAIL"


def main():
    # screen_apis.py 는 Excel 호환을 위해 utf-8-sig(BOM 포함)로 쓴다.
    # 그냥 'utf-8' 로 읽으면 첫 컬럼명이 '﻿compound_id' 가 되어 KeyError 가 난다.
    rows = list(csv.DictReader(RAW.open(encoding="utf-8-sig")))
    fields = list(rows[0].keys())
    targets = [r for r in rows
               if r.get("chembl_id") == "FAIL" or r.get("drugbank_id") == "FAIL"]
    if not targets:
        print("FAIL 행이 없습니다.")
        return
    print(f"재시도 대상 {len(targets)}건\n")
    changed = 0
    for r in targets:
        cb, db = unichem(r["inchikey"], r["compound_id"])
        mark = "그대로 FAIL" if cb == "FAIL" else "해결"
        print(f"  {r['compound_id']} {r['name_inn']:<22} chembl={cb:<16} "
              f"drugbank={db:<12} {mark}")
        if cb != "FAIL":
            r["chembl_id"], r["drugbank_id"] = cb, db
            r["retrieved_at"] = now()
            changed += 1
    if changed:
        with RAW.open("w", encoding="utf-8-sig", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    print(f"\n{changed}/{len(targets)}건 해결, coverage_raw.csv 갱신")


if __name__ == "__main__":
    main()
