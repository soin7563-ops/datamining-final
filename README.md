# 혼합 신경독성 근거망 — 데이터 마이닝 기말 프로젝트

INCB 통제 물질을 대상으로, 여러 공개 데이터베이스의 기록을 **식별자로 이어 붙여**
물질과 생물학적 노드(유전자·경로·질환·사건)의 근거망을 만들고,
두 물질이 **공통으로 건드리는 노드 수**를 세어 상호작용 가능성을 따진다.

예측 모형이 아니다. **기록된 사실을 모아 겹치는 지점을 세는 작업**이다.

---

## 보고서를 생성하려면 — 먼저 읽을 곳

보고서는 **`solar-pro-4`** 가 **`reasoning_effort: high`** 로 작성한다.
그 모델에게 줄 지시는 전부 **[`skill/SKILL.md`](skill/SKILL.md)** 에 있다.

| 파일 | 역할 |
|---|---|
| [`skill/SKILL.md`](skill/SKILL.md) | **여기서 시작.** 모델·추론 수준, 보고서 구조, 절마다 단어 예산, 지켜야 할 규칙 |
| [`skill/FINDINGS.md`](skill/FINDINGS.md) | 보고서에 들어갈 **모든 숫자와 결론 9개(C1–C9)**. 다시 계산하지 않는다 |
| [`skill/STYLE.md`](skill/STYLE.md) | 문체 규칙. 문장이 어색하면 **보고서가 아니라 이 파일을 고쳐서** 다시 생성한다 |
| [`skill/FIGURES.md`](skill/FIGURES.md) | 그림 9장의 배치 위치와 확정된 캡션 |
| [`skill/SOURCES.md`](skill/SOURCES.md) | DB 인용 의무, 검증된 외부 출처 3건, 안전 문구 |

재현성 기준: 두 번 돌리면 **표현은 달라져도 `FINDINGS.md` 의 C1–C9 는 달라지면 안 된다.**
어긋나면 파일이 아니라 그 실행이 틀린 것이다.

### 재현하려면 — 이 한 줄이면 된다

저장소 루트에서 **`solar-pro-4` · `reasoning_effort: high`** 로 실행한 뒤:

```
skill 을 읽고 보고서를 작성해줘.
```

지시는 전부 [`skill/SKILL.md`](skill/SKILL.md) 안에 있다. 읽을 파일도, 열지 말
파일도, 결과를 어디에 쓸지도 그 안에 적혀 있으므로 프롬프트에 더 적을 것이 없다.
루트의 [`AGENTS.md`](AGENTS.md) 가 같은 내용을 한 번 더 가리킨다.

**프롬프트에 적고 싶어지는 지시가 있다면 그건 스킬의 결함이다.** 프롬프트는 재현
시점에 존재하지 않는다.

생성 뒤:

```bash
python report/check_report.py      # 구조·분량·금지 표현·결론 C1–C9
python report/build_report.py      # report.md -> report.docx -> report.pdf (+ 쪽수)
```

---

## 지금 어디까지 왔나

| 단계 | 내용 | 상태 |
|---|---|---|
| 0 | DB 13종 접속 가능 여부 점검 | 완료 |
| 1 | INCB 대조표 → 마스터 목록 (373행 → 고유 화합물 320종) | 완료 |
| 2 | CTD 일괄 리포트 내려받기 (218 MB) | 완료 |
| 3 | 물질명 해결 (PubChem Title) | 완료 |
| 4 | CTD 매핑 + **역검증** (223종 채택, 97종 제외) | 완료 |
| 5 | API 기반 DB 8종 전수 스크린 (320종, 2,670회 조회) | 완료 |
| 6 | 커버리지 교차표 + 그림 4장 | 완료 |
| 7 | **격자 전수 계산** — 오피오이드 73 × 진정제 61 = 4,453쌍 | 완료 |
| 8 | 가산점 — 정신질환(MeSH F03) · 개인별 부작용 차이(ClinPGx) | 완료 |
| 9a | 최종 근거표 230행 (논문 357편) + 공통 유전자 **방향 판정** | 완료 |
| 9b | **세 번째 층위** — KEGG 사람 경로 + 수용체 분리 확인 | 완료 |
| 9c | `skill/` 5개 문서 — 모델 지시·숫자·문체·그림·출처 | 완료 |
| 10 | Solar Pro 4 로 보고서 생성 | 남음 |

**지금까지 나온 중심 결과.** 공통 노드가 1개라도 있는 쌍은 유전자 층에서 160쌍(3.6%),
**경로 층에서 413쌍(9.3%)**, 질환 층에서 587쌍(13.2%)이다. 허브 24개를 빼도 순서는
같다(3.6% → 4.9% → 6.9%). 그리고 공통 유전자는 거의 전부 **약동학**이다
(CYP3A4 128쌍 / 약력학은 KCNH2 4쌍뿐). 오피오이드는 OPRM1, 벤조디아제핀은 GABRA1 에
작용하므로, 서로 다른 수용체를 거쳐 같은 결과로 수렴하는 조합은 **유전자 층에 공통
노드를 남길 수 없다.** 근거망은 약동학적 경쟁을 유전자 층에서, 약력학적 수렴을
결과 층에서만 포착한다.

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
    fetch_ctd_vocab.py        CTD 질환 어휘집 → MeSH 트리 번호
    fetch_clinpgx.py          ClinPGx 변이 수준 약물유전체 자료
    resolve_names.py          CID -> PubChem 표준 이름
    extract_ctd.py            CTD에서 우리 물질 해당 행만 추출
    verify_ctd_map.py         매핑 역검증 (약어 충돌 제거)
    screen_apis.py            API 기반 DB 8종 전수 조회
    retry_unichem.py          UniChem FAIL 재시도
    retry_kegg.py             KEGG COMPOUND·DRUG 재조회 (--merge-only 가능)
    query_log.tsv             API 호출 1건 = 1행 (시각·URL·상태)
    ctd_disease_tree.csv      질환 ID → MeSH 트리 (F03 정신 / C10 신경계)
    clinpgx_*.csv             변이 주석 · 유전자 대조표 · 임상 지침
    ctd_chemical_map_verified.csv   매핑 판정 근거
experiment/                   계산한 것 (DB에 적혀 있지 않은 값)
  selection_criteria.md       **사전 선언문** — 규칙을 결과보다 먼저 고정한 기록
  grid_axes.csv               격자 축 명단 (물질 1종 = 1행, 제외 사유 포함)
  conn_test.py                DB 접속 점검
  build_coverage_table.py     교차표와 그림 생성
  build_grid.py               격자 4,453쌍 두 층위 계산
  build_controls.py           사전 고정 대조군 계산
  build_grid_figures.py       격자 결과 그림 4장
  build_psychiatric.py        가산점 ① 정신질환 (MeSH F03)
  build_pharmacogenomics.py   가산점 ② 개인별 부작용 차이 (ClinPGx)
  build_evidence_table.py     최종 근거표 (행마다 출처·원문·PMID·수집일)
  check_direction.py          공통 유전자의 방향 판정 (기질 / 조절자)
  build_pathway_layer.py      세 번째 층위 (KEGG 경로) + 수용체 분리 확인
  attempt_log.md              시도·실수·배운 점·개선 기록 (50항목)
skill/                        보고서를 쓸 모델이 읽는 지시 (영문)
  SKILL.md                    진입점 — 모델·구조·단어 예산·금지 규칙
  FINDINGS.md                 숫자와 결론 C1–C9 (재현성의 기준)
  STYLE.md                    문체 규칙 (보고서 대신 여기를 고친다)
  FIGURES.md                  그림 9장 배치와 확정 캡션
  SOURCES.md                  DB 인용 의무 · 외부 출처 3건 · 안전 문구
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
python data/coverage/screen_apis.py            # 5a 약 105분 (중단해도 이어서 진행)
python data/coverage/retry_unichem.py          # 5b 약 1분  (FAIL 재시도)
python data/coverage/retry_kegg.py             # 5c 약 22분 (COMPOUND·DRUG 재조회)
python data/coverage/fetch_ctd_vocab.py        # 5d 약 10초 (MeSH 트리 번호)
python data/coverage/fetch_clinpgx.py          # 5e 약 3분  (변이 수준 약물유전체)
python experiment/build_coverage_table.py      # 6  약 10초
python experiment/build_grid.py                # 7a 약 30초
python experiment/build_controls.py            # 7b 약 20초
python experiment/build_grid_figures.py        # 7c 약 30초
python experiment/build_psychiatric.py         # 8a 약 20초
python experiment/build_pharmacogenomics.py    # 8b 약 20초
python experiment/build_evidence_table.py      # 9a 약 20초 (최종 근거표 230행)
python experiment/check_direction.py           # 9a 약 20초 (공통 유전자 방향 판정)
python data/coverage/fetch_kegg_pathways.py    # 9b 약 10초 (KEGG 사람 경로 지도, 호출 2회)
python experiment/build_pathway_layer.py       # 9c 약 30초 (세 번째 층위 + 수용체)
```

4a→4b→4c 순서를 지켜야 한다. 역검증 없이 추출하면 약어 충돌로 거짓 연결
약 17,500행이 섞인다 (`experiment/attempt_log.md` 11번).
7a 는 `experiment/grid_axes.csv` 를 읽으므로 7b·7c 보다 먼저 돌려야 한다.

### 규칙을 결과보다 먼저 고정했다는 증거

`experiment/selection_criteria.md` 는 분석 규칙을 **결과가 나오기 전에** 적은
문서다. 고칠 때마다 무엇을 왜 바꿨는지, 그리고 그 시점에 무엇을 이미 알고
있었는지까지 적어 두었다. git 이력으로 순서를 확인할 수 있다.

| 커밋 | 내용 |
|---|---|
| `32217bd` | 커버리지 교차표를 열기 전에 선정 기준 작성 |
| `adf6e01` | 격자를 계산하기 전에 최종 조합 선정 규칙(C1–C4) 고정 |
| `4824186` | 격자를 계산하기 전에 축 명단 확정 |
| `3966f89` | 그 다음에 계산 |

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
  이름 불일치로 인한 거짓 0이 남아 있을 수 있다. 양성 대조 6종·음성 대조 2종으로
  점검했고(`attempt_log.md` 35번), iLINCS 의 낮은 수록률 22/320은 결함이 아니라
  실제 커버리지임을 확인했다.
- **"식별자로 잇는다"가 항상 더 낫지는 않다.** iLINCS 는 `cid` 필드가 전 종목 비어
  있고 `pubChemID` 도 일부만 차 있어, 디아제팜이 이름으로는 23건인데 `pubChemID`
  로는 11건이다. 원칙은 **DB 가 식별자를 실제로 채워 두었을 때** 성립한다.
- **CTD 행의 23.1%는 중첩 문장이다.** `[...]` 로 제3의 물질 작용을 감싼 행에서는
  주어가 우리 물질이 아닐 수 있다(측정용 기질, 운반되는 객체). 관계 자체는
  유효하므로 노드 판정은 유지하되, 근거표에는 원문을 그대로 싣는다.
- **노드 수는 근거량이 아니다.** 페노바르비탈의 사람 유전자 1,225개 중 968개(79%)가
  논문 한 편(PMID 19159669, 마이크로어레이)에서 나온다. 집중도 컬럼
  (`gene_conc` / `disease_conc`)으로 이 구조를 드러냈다.
- **허브 제거는 임상적으로 중요한 노드를 함께 지운다.** 호흡억제·혼수·무호흡·
  저산소증이 모두 허브 상위 24개에 든다. 제거 전후를 둘 다 보고한다.
- **격자 축 분류는 사람이 손으로 한 판단이다.** `grid_axes.csv` 에 물질별로
  근거를 적었고 경계 사례 5종은 제외 사유와 함께 남겼지만, 약리 계열 분류 자체에는
  이견의 여지가 있다.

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
