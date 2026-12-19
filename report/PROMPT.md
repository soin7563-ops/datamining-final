# 보고서를 생성할 때 쓰는 프롬프트

## 왜 짧은가

교수님은 **본인 프롬프트**로 재현한다. 우리가 긴 프롬프트로 좋은 결과를 뽑아도,
교수님이 짧게 시키면 다른 결과가 나온다. **프롬프트에만 있는 지시는 재현 시점에
존재하지 않는다.**

그래서 프롬프트는 "스킬을 읽어라" 한 줄이면 되게 만들었고, 실제 지시는 전부
`skill/` 안에 있다.

> **프롬프트에 뭔가 적고 싶어지면, 그건 `skill/` 에 적어야 한다는 신호다.**

---

## 전체 생성 (제출용)

모델 `solar-pro-4`, `reasoning_effort` 는 `skill/SKILL.md` 에 적힌 값.

```
이 저장소의 skill/SKILL.md 를 읽고, 거기 적힌 대로 최종 보고서를 작성해줘.
skill/ 의 나머지 문서(FINDINGS.md, STYLE.md, FIGURES.md, SOURCES.md)와
experiment/, data/ 의 산출물을 근거로 쓰고, 결과는 report/report.md 로 저장해줘.
```

끝나면:

```bash
python report/check_report.py      # 스킬을 지켰는지 검사
python report/build_report.py      # report.md -> report.docx
```

---

## 문체 탐침 (크레딧 절약용, 전체 생성 전에)

4,350 단어를 태워가며 말투를 고칠 이유가 없다. 두 절만 뽑아서 본다.
§1 은 요약, §6 은 가장 어려운 서술(기전 + 반대 방향 유전자)이라 문제가 다 드러난다.

```
이 저장소의 skill/SKILL.md 와 skill/STYLE.md, skill/FINDINGS.md 를 읽고,
보고서의 1절(Summary)과 6절(The selected combination and its evidence)
두 개만 작성해줘. 분량과 문체 규칙은 그대로 지켜줘.
결과는 report/probe.md 로 저장해줘.
```

```bash
python report/check_report.py report/probe.md   # 절이 2개뿐이라 구조 FAIL 은 무시
```

문체가 마음에 안 들면 **`report/probe.md` 를 고치지 않는다.**
`skill/STYLE.md` 를 고치고 탐침을 다시 돌린다.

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
