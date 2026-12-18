# 혼합 신경독성 근거망 — 데이터 마이닝 기말 프로젝트

INCB 통제 물질을 대상으로, 여러 공개 데이터베이스의 기록을 **식별자로 이어 붙여**
물질과 생물학적 노드(유전자·경로·질환·사건)의 근거망을 만들고,
두 물질이 **공통으로 건드리는 노드 수**를 세어 상호작용 가능성을 따진다.

예측 모형이 아니다. **기록된 사실을 모아 겹치는 지점을 세는 작업**이다.

---

## 지금 어디까지 왔나

| 단계 | 내용 | 상태 |
|---|---|---|
| 0 | DB 13종 접속 가능 여부 점검 | 완료 |
| 1 | INCB 대조표 → 마스터 목록 (373행 → 고유 화합물 320종) | 완료 |
| 2 | CTD 일괄 리포트 내려받기 (218 MB) | 완료 |
| 3 | 물질명 해결 (PubChem Title) | 완료 |
| 4 | CTD 매핑 + **역검증** (223종 채택, 97종 제외) | 완료 |
| 5 | API 기반 DB 7종 전수 스크린 (320종) | 진행 중 |
| 6 | 커버리지 교차표 + 그림 | 대기 |
| 7 | 연구 대상 선정 → 근거표 → 네트워크 → 보고서 | 대기 |

---

## 폴더 구성

```
data/                         관찰한 것 (DB에 기록되어 있는 값)
  source/                     원본 대조표 (INCB_PubChem_대조표.xlsx)
  build_master.py             1단계: 대조표 정규화
  incb_all_rows.csv           373행 전체 (원문 보존 + 분류)
  incb_compounds.csv          고유 화합물 320종 (마스터)
  coverage/
    fetch_ctd.py              CTD 일괄 리포트 내려받기
    resolve_names.py          CID -> PubChem 표준 이름
    extract_ctd.py            CTD에서 우리 물질 해당 행만 추출
    verify_ctd_map.py         매핑 역검증 (약어 충돌 제거)
    screen_apis.py            API 기반 DB 7종 전수 조회
    query_log.tsv             API 호출 1건 = 1행 (시각·URL·상태)
    ctd_chemical_map_verified.csv   매핑 판정 근거
experiment/                   계산한 것 (DB에 적혀 있지 않은 값)
  conn_test.py                DB 접속 점검
  build_coverage_table.py     교차표와 그림 생성
  attempt_log.md              시도·실수·배운 점·개선 기록
.cache/ctd/                   CTD 원본 (저장소에 넣지 않음, MANIFEST.tsv에 해시)
```

`data/`와 `experiment/`를 나눈 이유는 **관찰과 계산을 섞지 않기 위해서**다.
어떤 DB도 "물질 A와 물질 B가 상호작용한다"고 적어 두지 않았다.
그 관계는 우리가 계산해 낸 것이므로 `experiment/`에 둔다.

---

## 재현 방법

필요한 것: Python 3, `pandas`, `openpyxl`, `matplotlib`, 인터넷 연결.

```bash
python data/build_master.py                    # 1  약 5초
python data/coverage/fetch_ctd.py              # 2  약 1분 (218 MB 내려받기)
python data/coverage/resolve_names.py          # 3  약 10초
python data/coverage/extract_ctd.py            # 4a 약 3분 (매핑 생성)
python data/coverage/verify_ctd_map.py         # 4b 약 2분 (역검증)
python data/coverage/extract_ctd.py            # 4c 약 3분 (검증분만 재추출)
python data/coverage/screen_apis.py            # 5  약 60분 (중단해도 이어서 진행)
python experiment/build_coverage_table.py      # 6  약 10초
```

4a→4b→4c 순서를 지켜야 한다. 역검증 없이 추출하면 약어 충돌로 거짓 연결
약 17,500행이 섞인다 (`experiment/attempt_log.md` 11번).

---

## 기록 규칙

조회 결과는 네 가지로 구분해 적는다. **"없음"을 한 가지로 뭉뚱그리지 않는다.**

| 라벨 | 뜻 |
|---|---|
| 정수 / ID | 조회 성공, 기록 있음 |
| `0` | 조회 성공, 기록 없음 |
| `ID?` | 식별자를 해결하지 못함 |
| `FAIL` | 요청 실패 (사유는 `query_log.tsv`) |

모든 조회에 **조회 시각·URL·사용한 식별자**를 남긴다 (`query_log.tsv`).

물질을 이을 때는 **식별자로만 잇는다.** 이름이 비슷하다는 이유로 잇지 않는다.
우선순위: InChIKey → PubChem CID → CAS → 완전히 일치하는 이름.
이름으로 이은 것은 반드시 구조 식별자로 역검증한다.

---

## 알려진 한계

- **근거 공백이 물질군에 치우쳐 있다.** CTD 수록률은 벤조디아제핀 97%,
  바르비투르산계 90%, 합성 카티논 79%, 합성 칸나비노이드 71%,
  펜타닐 유사체 59%, 니타젠 27%. 320종 중 사람 유전자 근거를 가진 물질은
  94종(29%)뿐이다. 최근 등장한 물질일수록 비어 있다.
- **CTD 동적 조회 페이지는 프로그램 접근이 막혀 있다**(302, Location 헤더 없음).
  정적 일괄 리포트로 우회했다.
- **대조표 자체에 미확정 항목이 있다.** 조회 등급이 `High (CAS)`여도
  화학적 동일성이 보증되지 않는다. CID 16078(THC)은 INCB 3개 항목에
  공통으로 연결되어 있고, 그중 하나는 혼합물(대마 수지)이다.
- **보수적으로 제외한 탓에 잃은 것도 있다.** 예: `STP, DOM`은 CTD 쪽 항목이
  맞는데도 역조회가 실패해 제외됐다.
- `iLINCS`·`ClinicalTrials.gov`·`ClinPGx`·`KEGG`는 이름으로만 조회된다.
  이름 불일치로 인한 거짓 0이 남아 있을 수 있다.

---

## 출처와 인용 의무

| DB | 접근 | 비고 |
|---|---|---|
| PubChem (PUG REST) | CID | |
| CTD | 정적 일괄 리포트 | **인용 의무 있음** (ctdbase.org/about/legal.jsp) |
| UniChem (EBI) | InChIKey, v1 API | |
| ClinicalTrials.gov | API v2, 물질명 | |
| KEGG REST | 물질명 | |
| iLINCS | 물질명 | |
| ClinPGx | 물질명 | |
| INCB Yellow List 65th ed. / Green List 36th ed. | 수업 제공 대조표 | 작성일 2026-10-31 |

CTD 원본 파일의 SHA-256은 `.cache/ctd/MANIFEST.tsv`에 있다.

---

## 안전 범위

본 과제는 공개 데이터와 문헌을 이용한 분석이다. 통제물질의 구매·합성·취급·투여,
자가실험, 독성을 강화할 조합이나 용량의 탐색·실행을 다루지 않는다.
계산상의 후보는 치료제나 임상적으로 검증된 해독제가 아니며,
실제 중독 대응이나 복약 결정에 사용해서는 안 된다.
