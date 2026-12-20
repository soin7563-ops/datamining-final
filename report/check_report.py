"""생성된 보고서가 스킬이 시킨 대로 나왔는가.

왜 코드로 보는가
  공지는 "문체가 자연스럽지 않으면 사람이 보고서를 고치지 말고 skill 을 고치라"고
  했다. 그러려면 무엇이 어긋났는지가 먼저 보여야 한다. 눈으로 4,350 단어를 세는
  대신 이 스크립트가 센다.

단어 예산과 금지 표현은 **여기에 적지 않고 스킬에서 읽어 온다.**
두 곳에 적으면 언젠가 서로 달라지고, 그때 검사기는 거짓말을 시작한다.

사용법
  python report/check_report.py [경로]      기본값 report/report.md
종료 코드
  0 통과 / 1 위반 있음 / 2 보고서 없음
"""
import io
import pathlib
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = pathlib.Path(__file__).resolve().parents[1]
SK = ROOT / "skill"
DOC = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "report" / "report.md"

# 결론 C1–C9(+C3b)가 본문에 살아 있는지 보는 지문.
# 표현은 실행마다 달라져도 되지만, 이 값들이 사라지면 결론이 바뀐 것이다.
# 근거: skill/FINDINGS.md §0
CONCLUSIONS = {
    "C1 두 층위의 비율":            [["3.6"], ["13.2"]],
    "C2 공통 유전자는 약동학":       [["CYP3A4"], ["128"], ["KCNH2"]],
    "C3 구조적 이유":               [["OPRM1"], ["GABRA1"]],
    "C3b 세 층위와 경로":            [["9.3"], ["athway"], ["hsa04080", "Neuroactive"]],
    "C4 대조군이 뒤집힌다":          [["flunitrazepam", "Flunitrazepam"]],
    "C5 지목된 조합":               [["entanyl"], ["idazolam"]],
    "C6 방향을 보지 않는다":         [["ABCB1"], ["37"], ["induc"]],
    "C7 노드 수 != 근거량":          [["henobarbital"], ["968", "79%"]],
    "C8 결과층은 신경계가 아니다":    [["353"], ["F03"], ["C10"]],
    "C9 격자가 못 보는 유전자":       [["OPRM1"], ["ClinPGx"]],
}

if not DOC.exists():
    print(f"보고서가 없다: {DOC}")
    print("solar-pro-4 가 skill/SKILL.md 를 읽고 report/report.md 를 써야 한다.")
    sys.exit(2)

text = DOC.read_text(encoding="utf-8")
lines = text.splitlines()
bad = []


def fault(msg):
    bad.append(msg)


# ---- 스킬에서 예산을 읽어 온다 -------------------------------------------------
skill = (SK / "SKILL.md").read_text(encoding="utf-8")
budget = {}
for m in re.finditer(r"^\|\s*(\d)\s*\|\s*([^|]+?)\s*\|\s*(\d+)\s*\|", skill, re.M):
    budget[int(m.group(1))] = (m.group(2).strip(), int(m.group(3)))
total_budget = sum(w for _, w in budget.values())

# ---- 스킬에서 금지 표현을 읽어 온다 ---------------------------------------------
style = (SK / "STYLE.md").read_text(encoding="utf-8")
banned = []
block = style.split("## Banned constructions", 1)
if len(block) == 2:
    for row in block[1].split("## ")[0].splitlines():
        if row.startswith("|") and row.count("|") >= 3:
            for phrase in re.findall(r'"([^"]+)"', row.split("|")[1]):
                banned.append(phrase)

print(f"검사 대상: {DOC}")
print(f"예산 출처: skill/SKILL.md ({len(budget)}개 절, 합계 {total_budget:,} 단어)")
print(f"금지 표현: skill/STYLE.md ({len(banned)}개)\n")

# ---- 1. 구조 -----------------------------------------------------------------
print("=== 1. 구조 ===")
if not lines or not lines[0].startswith("# "):
    fault("첫 줄이 '# 제목'이 아니다")
heads = [(i + 1, m.group(1), m.group(2).strip())
         for i, ln in enumerate(lines)
         if (m := re.match(r"^##\s+(\d)\.\s+(.+)$", ln))]
nums = [int(n) for _, n, _ in heads]
print(f"  제목           {'OK' if lines and lines[0].startswith('# ') else 'FAIL'}")
print(f"  번호 붙은 절   {len(heads)}개 — {nums}")
if nums != list(range(1, 10)):
    fault(f"절은 '## 1.' ~ '## 9.' 9개여야 한다 (현재 {nums})")
if "## References" not in text:
    fault("'## References' 절이 없다")
if re.search(r"^---\s*$", text[:200], re.M) or text.lstrip().startswith("---"):
    fault("YAML front matter 로 보이는 블록이 있다 — 쓰지 않기로 했다")
if "<" in text and re.search(r"<(div|span|table|img|br|p)\b", text, re.I):
    fault("HTML 태그가 섞여 있다 — Markdown 만 쓴다")

# ---- 1b. 변환기가 조용히 망가뜨리는 것 ---------------------------------------------
# 여기 두 가지는 눈으로는 멀쩡해 보이는데 PDF 에서 깨진다. 실제로 깨진 적이 있다.
#   · 제목을 '# ' 두 줄로 나누면 제목 하나가 아니라 큰 제목 두 개가 된다.
#   · 표의 머리글 칸 수와 구분선 칸 수가 다르면 pandoc 이 표로 보지 않는다.
#     그러면 파이프 문자가 그대로 한 문단으로 찍힌다. Table 1 이 그렇게 날아갔다.
print("\n=== 1b. 변환에서 깨지는 구조 ===")
h1 = [(i + 1, ln) for i, ln in enumerate(lines) if ln.startswith("# ")]
if len(h1) == 1:
    print(f"  OK    제목 '# ' 1줄")
else:
    print(f"  FAIL  제목 '# ' 이 {len(h1)}줄 — " + ", ".join(f"{n}행" for n, _ in h1))
    fault(f"'# ' 로 시작하는 줄이 {len(h1)}개 — 제목은 한 줄이다. "
          "길면 부제는 제목 줄 아래 보통 문단으로 둔다")


def cells(row):
    """파이프 표 한 줄의 칸 수. 양끝 파이프는 테두리이므로 센 뒤 뺀다."""
    return len(row.strip().strip("|").split("|"))


tbl_bad = []
for i in range(len(lines) - 1):
    head, sep = lines[i].strip(), lines[i + 1].strip()
    if not (head.startswith("|") and re.match(r"^\|[\s:|-]*\|?$", sep)
            and "-" in sep):
        continue
    if cells(head) != cells(sep):
        tbl_bad.append((i + 1, cells(head), cells(sep), head[:52]))
if tbl_bad:
    for n, h, s, pre in tbl_bad:
        print(f"  FAIL  {n}행: 머리글 {h}칸 / 구분선 {s}칸 — {pre}…")
    fault(f"표 {len(tbl_bad)}개의 머리글과 구분선 칸 수가 다르다 — "
          "pandoc 이 표로 읽지 못하고 파이프 문자를 그대로 찍는다")
else:
    n_tbl = sum(1 for i in range(len(lines) - 1)
                if lines[i].strip().startswith("|")
                and re.match(r"^\|[\s:|-]*\|?$", lines[i + 1].strip())
                and "-" in lines[i + 1])
    print(f"  OK    표 {n_tbl}개 — 머리글과 구분선 칸 수가 모두 일치")

# ---- 1c. 표 번호와 참조 ---------------------------------------------------------
# 1b 가 통과해도 표가 어긋날 수 있다. 실제로 두 번 연속 이렇게 나왔다.
#   · 표 8개에 캡션 6개. 캡션 없는 표 뒤로 번호가 밀린다.
#   · 그래서 본문의 "(Table 5)" 가 세 쪽 뒤 엉뚱한 표를 가리켰다.
#   · 머리글에 빈 칸을 두면 변환 뒤 제목 없는 열이 생긴다.
# 캡션이 가리키는 대상이 맞는지는 기계가 볼 수 없다. 번호가 존재하는지,
# 캡션 없는 표가 있는지, 빈 머리글이 있는지까지가 여기서 볼 수 있는 것이다.
print("\n=== 1c. 표 번호와 참조 ===")

tbl_head = [i for i in range(len(lines) - 1)
            if lines[i].strip().startswith("|")
            and re.match(r"^\|[\s:|-]*\|?$", lines[i + 1].strip())
            and "-" in lines[i + 1]]

# 빈 줄만 사이에 둔 연속한 표는 한 덩어리로 본다. 캡션 하나가 둘을 묶어도 된다.
blocks = []
for i in tbl_head:
    if blocks and all(not lines[j].strip() or lines[j].strip().startswith("|")
                      for j in range(blocks[-1][-1], i)):
        blocks[-1].append(i)
    else:
        blocks.append([i])

CAP = re.compile(r"^\*\*Table\s+(\d+)\.")
caps = [(i + 1, int(m.group(1)))
        for i, ln in enumerate(lines) for m in [CAP.match(ln.strip())] if m]

uncaptioned = []
for blk in blocks:
    top = blk[0]
    if not any(CAP.match(lines[j].strip())
               for j in range(max(0, top - 3), top)):
        uncaptioned.append(top + 1)
if uncaptioned:
    print("  FAIL  캡션 없는 표: " + ", ".join(f"{n}행" for n in uncaptioned))
    fault(f"표 {len(uncaptioned)}개에 '**Table N.' 캡션이 없다 — 번호가 밀려서 "
          "본문의 'Table N' 이 다른 표를 가리키게 된다")
else:
    print(f"  OK    표 덩어리 {len(blocks)}개 — 전부 캡션이 붙어 있다")

# 그림 캡션은 이미지 링크 안에만 있다. 표 규칙을 그림에 옮겨 적으면
# 굵은 캡션 한 줄 + 그림 아래 같은 문장, 이렇게 두 번 찍힌다. 실제로 4장이 그랬다.
dup_fig = [i + 1 for i, ln in enumerate(lines)
           if re.match(r"^\*\*Figure\s+\d", ln.strip())]
if dup_fig:
    print("  FAIL  굵은 그림 캡션 줄: " + ", ".join(f"{n}행" for n in dup_fig))
    fault(f"그림 캡션이 {len(dup_fig)}번 본문에 따로 적혔다 — 캡션은 "
          "`![Figure N. …](…)` 안에만 둔다. 그렇지 않으면 같은 문장이 두 번 찍힌다")
else:
    print("  OK    그림 캡션이 본문에 중복으로 적히지 않았다")

# 스킬이 못박은 여덟 개의 표가 전부 있는가. 캡션과 내용이 어긋나지 않게 하려면
# 캡션 자체를 고정하는 편이 확실하다 (결론 C1–C9 를 고정한 것과 같은 이유).
want = re.findall(r"`(\*\*Table \d+\.[^`]+\*\*)`", skill)
if want:
    missing = [w for w in want if w not in text]
    if missing:
        print(f"  FAIL  빠진 표 {len(missing)}개: "
              + "; ".join(w[:46] + "…" for w in missing))
        fault(f"스킬이 못박은 표 {len(missing)}개가 없다 — 표로 적을 것을 "
              "줄글로 바꾸지 않는다. 셋 이상 나란한 값은 표가 읽기 쉽다")
    else:
        print(f"  OK    스킬이 못박은 표 {len(want)}개 전부 있음")

cap_nums = [n for _, n in caps]
if cap_nums != list(range(1, len(cap_nums) + 1)):
    print(f"  FAIL  캡션 번호 {cap_nums}")
    fault(f"표 캡션 번호가 1부터 차례가 아니다: {cap_nums}")
else:
    print(f"  OK    캡션 번호 1–{len(cap_nums)} 차례대로")

# 본문이 부르는 번호가 실재하는가
fig_n = {int(m.group(1)) for m in re.finditer(r"!\[Figure\s+(\d+)\.", text)}
miss = []
for kind, have in (("Table", set(cap_nums)), ("Figure", fig_n)):
    for m in re.finditer(rf"\b{kind}\s+(\d+)\b", text):
        if int(m.group(1)) not in have:
            miss.append(f"{kind} {m.group(1)}")
if miss:
    print("  FAIL  없는 번호를 부른다: " + ", ".join(sorted(set(miss))))
    fault("본문이 존재하지 않는 " + ", ".join(sorted(set(miss))) + " 을 가리킨다")
else:
    print("  OK    본문이 부르는 표·그림 번호가 전부 실재한다")

# 맨 앞 칸이 빈 것은 행 제목 열이다 ("| | Fentanyl | Midazolam |"). 정상이므로 뺀다.
# 문제는 그 뒤가 비는 경우다. 두 열을 한 제목으로 묶으려고 빈 칸을 넣은 것인데,
# 마크다운에는 칸 합치기가 없어서 변환하면 제목 없는 열로 남는다.
empty_hdr = [i + 1 for i in tbl_head
             if any(c.strip() == ""
                    for c in lines[i].strip().strip("|").split("|")[1:])]
if empty_hdr:
    print("  FAIL  빈 머리글 칸: " + ", ".join(f"{n}행" for n in empty_hdr))
    fault(f"표 {len(empty_hdr)}개의 머리글에 이름 없는 열이 있다 — 마크다운에는 "
          "칸 합치기가 없다. 열마다 이름을 붙이거나 표를 둘로 나눈다")
else:
    print("  OK    머리글에 이름 없는 열 없음 (맨 앞 칸은 행 제목으로 허용)")

# ---- 2. 절별 단어 수 ------------------------------------------------------------
print("\n=== 2. 절별 단어 수 (예산 대비) ===")
bounds = [h[0] for h in heads] + [len(lines) + 1]
ref_at = next((i + 1 for i, ln in enumerate(lines) if ln.startswith("## References")), None)
if ref_at:
    bounds[-1] = ref_at
total = 0
sec = {}                      # 절 번호 -> 본문. 아래 3c 등에서 다시 쓴다
for k, (ln_no, n, title) in enumerate(heads):
    body = "\n".join(lines[ln_no:bounds[k + 1] - 1])
    body = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", body)      # 그림 캡션은 세지 않는다
    body = re.sub(r"^\|.*\|$", "", body, flags=re.M)      # 표 안의 값도 세지 않는다
    sec[int(n)] = body                                    # 아래 3c 등에서 다시 쓴다
    w = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’%.\-]*", body))
    total += w
    exp = budget.get(int(n))
    if not exp:
        print(f"  §{n} {title[:38]:<38} {w:>5}  (예산 없음)")
        continue
    over = w - exp[1]
    # 초과만 보면 절을 통째로 빼먹은 보고서가 통과한다. 미달도 본다.
    # 짧은 것 자체는 미덕이지만(배점 5), 예산의 1/3도 못 채웠다면 쓴 게 아니라 뺀 것이다.
    if w < exp[1] * 0.35:
        mark = "FAIL"
        fault(f"§{n} 이 예산의 35%에 못 미친다 ({w}/{exp[1]}) — 내용이 빠진 것으로 본다")
    elif over <= 0:
        mark = "OK  "
    elif over <= exp[1] * 0.15:
        mark = "WARN"
    else:
        mark = "FAIL"
        fault(f"§{n} 이 예산을 {over}단어 초과 (15% 넘음)")
    print(f"  §{n} {title[:38]:<38} {w:>5} / {exp[1]:<5} {mark} {over:+}")
print(f"  {'합계':<42} {total:>5} / {total_budget}")
if total > total_budget * 1.15:
    fault(f"전체가 예산을 {total - total_budget}단어 초과")
est = total / 400 + len(re.findall(r"!\[", text)) * 0.45
print(f"  쪽수 추정 약 {est:.1f}쪽 (본문 400단어/쪽 + 그림 0.45쪽 가정, 참고용)")
if est > 20:
    fault(f"20쪽 상한을 넘을 것으로 보인다 (추정 {est:.1f}쪽)")

# ---- 3. 금지 표현 ---------------------------------------------------------------
print("\n=== 3. 금지 표현 ===")
hits = []
for ph in banned:
    for i, ln in enumerate(lines, 1):
        if ph.lower() in ln.lower():
            hits.append((i, ph))
if hits:
    for i, ph in hits[:20]:
        print(f"  FAIL  {i}행: \"{ph}\"")
    if len(hits) > 20:
        print(f"  … 외 {len(hits) - 20}건")
    fault(f"금지 표현 {len(hits)}건 — STYLE.md 를 고쳐 다시 생성한다")
else:
    print("  OK    없음")

# ---- 3b. 기계적 세부와 과제 언급 ----------------------------------------------------
# 읽는 사람이 커밋 해시를 색상 코드로 오해한 적이 있다. 보고서는 행위를 적는 자리다.
# 그리고 보고서는 스스로 서야 하므로 과제·교안·채점자를 가리키지 않는다 (SKILL §7-8,9).
print("\n=== 3b. 기계적 세부 · 과제 언급 ===")
mech = []
for i, ln in enumerate(lines, 1):
    if ln.lstrip().startswith(("|", ">")) or "](" in ln:
        continue                       # 표·인용·링크는 따로 본다
    for m in re.finditer(r"`([0-9a-f]{7,40})`", ln):
        mech.append((i, f"커밋 해시로 보이는 것 `{m.group(1)}`"))
    for m in re.finditer(r"`([A-Za-z_][A-Za-z0-9_]*\.(?:py|csv|md))`", ln):
        mech.append((i, f"본문 속 파일 이름 `{m.group(1)}`"))
BRIEF = ["course material", "the course", "the assignment", "the brief",
         "the rubric", "the grader", "marking criteri", "the syllabus"]
for i, ln in enumerate(lines, 1):
    for w in BRIEF:
        if w in ln.lower():
            mech.append((i, f'과제를 가리키는 말 "{w}"'))
if mech:
    for i, why in mech[:12]:
        print(f"  FAIL  {i}행: {why}")
    if len(mech) > 12:
        print(f"  … 외 {len(mech) - 12}건")
    fault(f"기계적 세부·과제 언급 {len(mech)}건 — SKILL.md §7 규칙 8·9")
else:
    print("  OK    없음")

# ---- 3c. 요약은 숫자로 시작하지 않는다 ------------------------------------------------
# §1 이 수치표처럼 읽히면 건너뛴다. 숫자는 근거가 있는 본문에서 밝힌다 (SKILL §1).
print("\n=== 3c. 요약의 숫자 밀도 ===")
s1 = sec.get(1, "")
nums = re.findall(r"(?<![\w.])\d[\d,.]*%?", s1)
if len(nums) > 5:
    print(f"  FAIL  §1 에 숫자 {len(nums)}개: {', '.join(nums[:8])}")
    fault(f"§1 숫자 {len(nums)}개 — 상한 5개. 세 백분율은 §5 에 둔다")
else:
    print(f"  OK    §1 숫자 {len(nums)}개 / 상한 5개")

# ---- 3d. 스킬의 말투가 보고서에 새어 나왔는가 -------------------------------------
# 스킬은 작성자에게 명령하고, 보고서는 독자에게 설명한다. 명령문이 보고서에 남아
# 있으면 모델이 지시를 서술로 착각한 것이다. 실제로 "Report this as a sequence of
# acts." 가 §6 본문에 그대로 남았다 — SKILL.md 의 "Say it as a sequence of acts" 다.
# n-gram 겹침으로는 못 잡는다. 절 제목부터 스킬에 지정돼 있어 겹침이 200건을 넘는다.
# 잡히는 것은 어휘가 아니라 말투다.
print("\n=== 3d. 지시문 말투가 남아 있는가 ===")
prose = []
for ln in lines:
    s = ln.strip()
    if not s or s.startswith(("#", "|", ">", "![", "*")) or re.match(r"^\d+\.\s", s):
        continue
    prose.append(s)
sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", " ".join(prose)) if s.strip()]

# 'Name' 은 뺀다 — "Name matching failed…" 처럼 명사로 시작하는 문장이 있다.
IMPER = (r"^(Report|Say|Write|Keep|Use|Treat|Delete|Cite|Put|Give|Make|Read|"
         r"Avoid|Prefer|Choose|Do not|Never|Always|Remember)\b")
META = [r"this section is about", r"belongs? to\s*§", r"this report (will|should|must)",
        r"as (described|stated) (above|below) in\s*§", r"the section that follows",
        r"\bwe (will|shall) (now|next)\b",
        # 보고서가 자기 편집 방침을 설명하는 문장. 스킬의 지시가 서술로 바뀐 것이다.
        # 실제로 남았던 것: "the report states the order, not the commit identifiers."
        r"\bthe report (states|gives|names|lists|reports|does not)\b",
        r"\bis (reported|stated|named) (here|in this report)\b"]
voice = [("명령문", s) for s in sentences if re.match(IMPER, s)]
voice += [("자기 구조 해설", s) for s in sentences
          if any(re.search(p, s, re.I) for p in META)]
if voice:
    for kind, s in voice[:10]:
        print(f"  FAIL  {kind}: {s[:92]}")
    if len(voice) > 10:
        print(f"  … 외 {len(voice) - 10}건")
    fault(f"지시문 말투 {len(voice)}건 — 스킬이 작성자에게 한 말이 본문에 남았다. "
          "고칠 곳은 보고서가 아니라 그 지시를 담은 skill/ 쪽 문장이다")
else:
    print(f"  OK    본문 {len(sentences)}문장 — 명령문·자기 해설 0건")

# ---- 4. 그림 -------------------------------------------------------------------
print("\n=== 4. 그림 ===")
figs = re.findall(r"!\[([^\]]*)\]\(([^)]+)\)", text)
missing = [p for _, p in figs if not (DOC.parent / p).resolve().exists()]
print(f"  참조 {len(figs)}장" + (f" — 없는 파일: {', '.join(missing)}" if missing else " — 전부 존재"))
if missing:
    fault(f"없는 그림을 참조한다: {', '.join(missing)}")
if len(figs) < 11:
    fault(f"그림이 {len(figs)}장뿐이다 — FIGURES.md 는 12장을 배치하라고 한다")
nocap = [c for c, _ in figs if not re.match(r"\s*Figure \d", c)]
if nocap:
    fault(f"캡션이 'Figure N.' 으로 시작하지 않는 그림 {len(nocap)}장")

# ---- 5. 결론 C1–C9 --------------------------------------------------------------
print("\n=== 5. 결론 C1–C9 가 본문에 남아 있는가 ===")
for name, groups in CONCLUSIONS.items():
    lost = [g for g in groups if not any(tok in text for tok in g)]
    ok = not lost
    print(f"  {'OK  ' if ok else 'FAIL'}  {name}"
          + ("" if ok else f" — 빠진 것: {', '.join('/'.join(g) for g in lost)}"))
    if not ok:
        fault(f"{name} 가 본문에서 사라졌다 — 재현성 기준 위반")

# ---- 6. 금지된 표현 방식 ---------------------------------------------------------
print("\n=== 6. 이 프로젝트가 하지 않기로 한 말 ===")
for word, why in [("predict", "예측 모형이 아니다"),
                  ("machine learning", "학습하지 않는다"),
                  ("risk score", "점수를 매기지 않는다")]:
    n = len(re.findall(word, text, re.I))
    print(f"  {'OK  ' if n == 0 else 'FAIL'}  \"{word}\" {n}회 — {why}")
    if n:
        fault(f"\"{word}\" 가 {n}회 쓰였다 — {why}")

print("\n" + "=" * 60)
if bad:
    print(f"FAIL {len(bad)}건\n")
    for b in bad:
        print(f"  · {b}")
    print("\n보고서를 손으로 고치지 않는다. skill/ 을 고치고 다시 생성한다.")
    sys.exit(1)
print("PASS — 보고서가 스킬을 지켰다. python report/build_report.py 로 DOCX 생성.")
