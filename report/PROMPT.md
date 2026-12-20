# 보고서를 생성할 때 쓰는 프롬프트

## 왜 짧은가

교수님은 **본인 프롬프트**로 재현한다. 우리가 긴 프롬프트로 좋은 결과를 뽑아도,
교수님이 짧게 시키면 다른 결과가 나온다. **프롬프트에만 있는 지시는 재현 시점에
존재하지 않는다.**

그래서 프롬프트는 "스킬을 읽어라" 한 줄이면 되게 만들었고, 실제 지시는 전부
`skill/` 안에 있다.

> **프롬프트에 뭔가 적고 싶어지면, 그건 `skill/` 에 적어야 한다는 신호다.**

---

## 재현하는 쪽이 쓰는 프롬프트 (기준형)

교수님은 저장소를 받아 그 안에서 돌린다. 그때는 이것으로 충분하다.

```
skill 을 읽고 보고서를 작성해줘.
```

이 한 줄이 통하도록 세 군데를 깔아 두었다.

| 장치 | 역할 |
|---|---|
| 루트 `AGENTS.md` | 코덱스 계열이 자동으로 읽는 파일. "보고서를 쓰라는 말을 들었다면 `skill/SKILL.md` 로 가라" |
| `README.md` 상단 | 사람이 저장소를 열었을 때 처음 보는 자리에서 같은 곳을 가리킨다 |
| `SKILL.md` 머리말 | `name` · `description` 을 달아 스킬로 적재될 수 있게 했다 |

`check_skill.py` 5절이 이 셋과 **"스킬 안에 절대경로가 없을 것"** 을 매번 검사한다.
절대경로가 하나라도 박히면 다른 기계에서 그대로 깨지기 때문이다.

---

## 우리 쪽 실행에서만 한 줄을 더 붙인다

AIMy 세션은 `C:\Users\csb75` 에서 시작한다. 저장소 안이 아니다. 그래서
**우리 실행에서만** 맨 앞에 폴더를 알려 준다. 이 줄은 스킬에 넣지 않는다 —
넣으면 교수님 쪽에서 틀린 경로가 된다.

---

## 먼저 — "이 저장소"라고 쓰면 못 알아듣는다

실제로 한 번 실패했다. Solar 가 `C:\Users\csb75` 에서 돌고 있었고 거기엔
저장소가 없어서, "이 저장소의 skill/SKILL.md" 를 찾다가 포기했다.

**둘 중 하나를 반드시 한다.**

1. 저장소 안에서 실행한다 — 세션을 시작하기 전에
   `cd C:\Users\csb75\datamining_final`
2. 또는 프롬프트에 **절대경로**를 적는다 (아래 프롬프트는 이쪽으로 써 두었다)

상대경로를 쓰면 모델의 작업 디렉터리가 어디냐에 따라 결과가 갈린다.
교수님이 재현할 때는 저장소를 받아 그 안에서 돌릴 테니 상대경로가 맞지만,
우리 쪽 실행에서는 절대경로가 안전하다.

---

## 한 번 돌릴 때 얼마나 드는가

`skill/` 5개 문서만 읽으면 입력 약 **12,000 토큰**, 보고서 출력 약 **6,100 토큰**.
합쳐서 한 번에 **2만 토큰 안팎**이다.

`experiment/` 의 큰 CSV 를 열면 이 값이 **28배**까지 뛰고 512K 컨텍스트를 넘겨
실패한다. 그래서 `skill/SKILL.md` §3 에 열지 말 파일 목록을 박아 두었다.
숫자는 전부 `FINDINGS.md` 에 이미 들어 있다.

| 작업 | 입력 | 출력 |
|---|---:|---:|
| 문체 탐침 (§1 + §6) | 약 10,000 | 약 1,300 |
| 절 하나 다시 쓰기 | 약 12,000 | 약 700 |
| 전체 보고서 | 약 12,000 | 약 6,100 |
| 재현성 점검 (전체 1회 더) | 약 12,000 | 약 6,100 |

**크레딧 환산은 AIMy 가 공개하지 않으므로 추정하지 않는다.**
문체 탐침을 돌리기 직전과 직후의 크레딧을 적어 두면 그 차이가 실측값이고,
전체 생성은 대략 그 3~4배로 보면 된다.

---

## 전체 생성 (제출용)

모델 `solar-pro-4`, `reasoning_effort` 는 `skill/SKILL.md` 에 적힌 값.

```
C:\Users\csb75\datamining_final 가 프로젝트 폴더야.

C:\Users\csb75\datamining_final\skill\SKILL.md 를 읽고, 거기 적힌 대로
최종 보고서를 작성해줘. 같은 폴더의 FINDINGS.md, STYLE.md, FIGURES.md,
SOURCES.md 도 함께 읽어. SKILL.md 3절에 "열지 말 파일" 목록이 있으니
그건 지켜줘.

결과는 C:\Users\csb75\datamining_final\report\report.md 로 저장해줘.
```

끝나면:

```bash
python report/check_report.py      # 스킬을 지켰는지 검사
python report/build_report.py      # report.md -> report.docx -> report.pdf (+ 쪽수)
```

변환은 AI 크레딧을 쓰지 않는다. `build_report.py` 가 Word 로 PDF 를 만들고
쪽수를 세어 20쪽 상한을 넘었는지 알려 준다. 넘었으면 보고서 본문이 아니라
`skill/` 의 분량 지시를 고친 뒤 다시 생성한다 (배점 4).

---

## 문체 탐침 (크레딧 절약용, 전체 생성 전에)

4,350 단어를 태워가며 말투를 고칠 이유가 없다. 두 절만 뽑아서 본다.
§1 은 요약, §6 은 가장 어려운 서술(기전 + 반대 방향 유전자)이라 문제가 다 드러난다.

```
C:\Users\csb75\datamining_final 가 프로젝트 폴더야.

C:\Users\csb75\datamining_final\skill\ 의 SKILL.md, STYLE.md, FINDINGS.md,
FIGURES.md 를 읽고, 보고서의 1절(Summary)과 6절(The selected combination
and its evidence) 두 개만 작성해줘. 다른 절은 쓰지 마.
분량과 문체 규칙은 그대로 지켜줘. SKILL.md 3절의 "열지 말 파일" 목록은 지켜줘.

결과는 C:\Users\csb75\datamining_final\report\probe.md 로 저장해줘.
```

```bash
python report/check_report.py report/probe.md   # 절이 2개뿐이라 구조 FAIL 은 무시
```

문체가 마음에 안 들면 **`report/probe.md` 를 고치지 않는다.**
`skill/STYLE.md` 를 고치고 탐침을 다시 돌린다.

---

## 절 하나만 다시 쓰기 (내용 수정용 — 가장 아끼는 방법)

보고서를 읽고 "5절 방향이 틀렸다", "6절에 이 얘기가 빠졌다" 싶을 때
**전체를 다시 쓰지 않는다.** 해당 절만 다시 받아서 갈아 끼운다.

먼저 `skill/` 에서 그 절과 관련된 파일을 고친 뒤:

```
C:\Users\csb75\datamining_final 가 프로젝트 폴더야.

C:\Users\csb75\datamining_final\skill\ 의 SKILL.md, STYLE.md, FINDINGS.md,
FIGURES.md 를 읽고, 보고서의 N절만 다시 작성해줘. 기존 report\report.md 의
N절을 대체할 내용이고, 다른 절은 건드리지 마. 분량·문체 규칙은 그대로.

결과는 C:\Users\csb75\datamining_final\report\section_N.md 로 저장해줘.
```

받은 뒤 `report/report.md` 의 해당 `## N.` 블록을 통째로 바꾸고 다시 검사한다.
(이건 "사람이 보고서 글을 고치는 것"이 아니다 — 모델이 쓴 절을 모델이 쓴 절로
바꾸는 것이고, 수정의 근거는 `skill/` 에 남는다.)

```bash
python report/check_report.py
```

입력은 전체 생성과 비슷한데 출력이 1/9 이라, 한 절 고치는 값이 전체의
**절반도 안 된다.** 내용 수정은 대부분 이 경로로 한다.

---

## 재현성 자체 점검 (제출 전 1회)

교수님이 하기 전에 우리가 먼저 해 본다. 같은 프롬프트로 한 번 더 돌려
`report/rerun.md` 로 저장한 뒤:

```bash
python report/check_report.py report/rerun.md
```

표현은 달라도 되고, **C1–C9 가 전부 OK 면 통과**다.
하나라도 FAIL 이면 스킬이 느슨한 것이므로 `skill/FINDINGS.md` 의 해당 결론을
더 분명히 적고 다시 돌린다.

---

## 고칠 때 어디를 고치는가

| 증상 | 고칠 파일 |
|---|---|
| 문장이 어색하다 · 장황하다 · AI 티가 난다 | `skill/STYLE.md` |
| 내용이 빠졌다 · 숫자가 틀렸다 · 과장했다 | `skill/FINDINGS.md` |
| 절 구성이 이상하다 · 분량 배분이 안 맞는다 | `skill/SKILL.md` §6 |
| 그림이 엉뚱한 자리에 있다 · 캡션이 다르다 | `skill/FIGURES.md` |
| 출처 표기가 틀렸다 · 인용이 빠졌다 | `skill/SOURCES.md` |

보고서 본문을 손으로 고치는 것은 공지가 금지했다.
