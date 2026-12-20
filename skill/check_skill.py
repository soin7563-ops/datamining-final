"""스킬이 가리키는 파일이 실제로 있는가, 그리고 숫자가 산출물과 맞는가.

보고서를 쓸 모델은 이 폴더의 말을 그대로 믿는다. 가리키는 파일이 없거나
적어둔 숫자가 산출물과 다르면 재현성이 그 자리에서 깨진다. 그래서 검사한다.
"""
import csv
import io
import pathlib
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = pathlib.Path(__file__).resolve().parents[1]
SK = ROOT / "skill"
fail = []


def check(name, ok, detail=""):
    print(f"  {'PASS' if ok else 'FAIL'}  {name}" + (f" — {detail}" if detail else ""))
    if not ok:
        fail.append(name)


def read(p):
    with io.open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


# 스킬 문서는 형식을 설명하려고 가짜 경로를 보여 준다. 그것까지 찾으면 안 된다.
PLACEHOLDER = ("fig_name.png", "section_N.md", "table_*.csv", "fig_*.png")

print("=== 1. 스킬이 가리키는 파일이 전부 있는가 ===")
text = {p.name: p.read_text(encoding="utf-8") for p in SK.glob("*.md")}
refs = set()
for body in text.values():
    refs |= set(re.findall(r"`(?:\.\./)?((?:data|experiment|skill)/[A-Za-z0-9_./*-]+)`", body))
    refs |= set(re.findall(r"\]\((?:\.\./)?((?:data|experiment|skill)/[A-Za-z0-9_./-]+)\)", body))
refs = {r for r in refs if not any(r.endswith(p) for p in PLACEHOLDER)}
missing = []
for r in sorted(refs):
    if "*" in r:
        if not list(ROOT.glob(r)):
            missing.append(r)
    elif not (ROOT / r).exists():
        missing.append(r)
check(f"경로 참조 {len(refs)}건", not missing, "없는 파일: " + ", ".join(missing) if missing else "전부 존재")

print("\n=== 2. FIGURES.md 가 지정한 그림이 전부 있는가 ===")
figs = [f for f in re.findall(r"(?:\.\./)?(experiment/fig_[a-z_]+\.png)", text["FIGURES.md"])
        if not f.endswith("fig_name.png")]
gone = [f for f in figs if not (ROOT / f).exists()]
check(f"그림 {len(set(figs))}장", not gone, ", ".join(gone) if gone else "전부 존재")
have = {p.name for p in (ROOT / "experiment").glob("fig_*.png")}
used = {f.split("/")[-1] for f in figs}
print(f"        저장소에 {len(have)}장, 스킬이 쓰는 것 {len(used)}장, "
      f"쓰지 않는 것: {', '.join(sorted(have - used)) or '없음'}")

# 보고서 본문은 영문 전용이므로 그림 안의 글자도 영문이어야 한다 (공지 배점 3).
# PNG 안의 글자는 읽을 수 없으니, 그림을 그리는 스크립트에서 "화면에 찍히는 문자열"만
# 골라 한글이 남아 있는지 본다. 주석과 docstring, print() 인자는 국문이어도 된다
# (공지: 보고서 외 자료는 국문 가능).
import ast

DRAW = {"text", "annotate", "set_title", "set_xlabel", "set_ylabel", "suptitle",
        "set_xticklabels", "set_yticklabels", "legend", "bar_label", "set_label"}
HANGUL = re.compile(r"[가-힣]")


def drawn_strings(tree):
    """그리기 호출의 인자, 그리고 그 인자로 넘어가는 모듈 수준 dict 의 값."""
    out = []
    passed = set()          # 그리기 호출에 이름으로 넘어간 변수들
    for n in ast.walk(tree):
        if not (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                and n.func.attr in DRAW):
            continue
        for a in list(n.args) + [k.value for k in n.keywords]:
            for s in ast.walk(a):
                if isinstance(s, ast.Constant) and isinstance(s.value, str):
                    out.append(s.value)
                elif isinstance(s, ast.Name):
                    passed.add(s.id)
    # MARK, DISP_O 처럼 라벨을 담아 두는 dict 는 호출 밖에 있으므로 따로 집는다.
    for n in ast.walk(tree):
        if isinstance(n, ast.Assign) and any(
                isinstance(t, ast.Name) and t.id in passed for t in n.targets):
            for s in ast.walk(n.value):
                if isinstance(s, ast.Constant) and isinstance(s.value, str):
                    out.append(s.value)
    return out


ko_in_fig = []
for src in sorted((ROOT / "experiment").glob("build_*.py")):
    # 일부 스크립트는 BOM 으로 저장돼 있다. utf-8 로 읽으면 ast 가 U+FEFF 에서 터진다.
    tree = ast.parse(src.read_text(encoding="utf-8-sig"))
    bad = sorted({s for s in drawn_strings(tree) if HANGUL.search(s)})
    if bad:
        ko_in_fig.append(f"{src.name}: " + " / ".join(b[:40] for b in bad[:3]))
check("그림에 찍히는 글자는 전부 영문", not ko_in_fig,
      "; ".join(ko_in_fig) if ko_in_fig else "한글 라벨 0건")

print("\n=== 3. FINDINGS.md 의 숫자가 산출물과 맞는가 ===")
F = text["FINDINGS.md"]
pairs = read(ROOT / "experiment" / "table_grid_pairs.csv")
g = sum(1 for p in pairs if int(p["shared_genes"]) > 0)
d = sum(1 for p in pairs if int(p["shared_disease"]) > 0)
both = sum(1 for p in pairs if int(p["shared_genes"]) > 0 and int(p["shared_disease"]) > 0)
check("쌍 총수 4,453", len(pairs) == 4453 and "4,453" in F, f"산출물 {len(pairs)}")
check("유전자 층 160쌍", g == 160 and "160" in F, f"산출물 {g}")
check("질환 층 587쌍", d == 587 and "587" in F, f"산출물 {d}")
check("두 층 모두 102쌍", both == 102 and "102" in F, f"산출물 {both}")
check("어느 층에도 없음 3,808쌍", len(pairs) - g - d + both == 3808 and "3,808" in F,
      f"산출물 {len(pairs) - g - d + both}")

ev = read(ROOT / "experiment" / "table_final_evidence.csv")
check("근거표 230행", len(ev) == 230 and "230" in F, f"산출물 {len(ev)}")
pm = {x for r in ev for x in (r["pmids"] or "").split("|") if x}
check("논문 357편", len(pm) == 357 and "357" in F, f"산출물 {len(pm)}")

# 세 번째 층위. FINDINGS §5b 의 숫자가 산출물과 맞는지 본다.
pp = read(ROOT / "experiment" / "table_pathway_pairs.csv")
n_path = sum(1 for r in pp if int(r["shared_paths"]) > 0)
n_nohub = sum(1 for r in pp if int(r["shared_paths_nonhub"]) > 0)
n_nogene = sum(1 for r in pp if int(r["shared_paths"]) > 0
               and int(r["shared_genes"]) == 0)
n_4080 = sum(1 for r in pp if r["shares_hsa04080"] == "1")
n_4080_ng = sum(1 for r in pp if r["shares_hsa04080"] == "1"
                and int(r["shared_genes"]) == 0)
check("경로 층 413쌍 (9.3%)", n_path == 413 and "413" in F and "9.3" in F,
      f"산출물 {n_path}")
check("허브 제외 220쌍 (4.9%)", n_nohub == 220 and "220" in F and "4.9" in F,
      f"산출물 {n_nohub}")
check("공통 유전자 0인데 공통 경로 257쌍", n_nogene == 257 and "257" in F,
      f"산출물 {n_nogene}")
check("hsa04080 공유 90쌍 중 56쌍은 유전자 0",
      n_4080 == 90 and n_4080_ng == 56 and "90" in F and "56" in F,
      f"산출물 {n_4080}/{n_4080_ng}")

rc = read(ROOT / "experiment" / "table_receptors.csv")
shared_rec = sum(1 for r in rc if r["shared"] == "1")
op_only = sum(1 for r in rc if int(r["n_opioid"]) and not int(r["n_sedative"]))
se_only = sum(1 for r in rc if int(r["n_sedative"]) and not int(r["n_opioid"]))
oprm1 = next((r for r in rc if r["gene_symbol"] == "OPRM1"), None)
gabra1 = next((r for r in rc if r["gene_symbol"] == "GABRA1"), None)
check("수용체 15개 · 오피오이드 전용 6 · 진정제 전용 9",
      len(rc) == 15 and op_only == 6 and se_only == 9,
      f"산출물 {len(rc)}/{op_only}/{se_only}")
# 이 프로젝트 주장의 핵심. 하나라도 공유되면 C3 가 무너진다.
check("수용체 교집합 0 (C3 의 근거)", shared_rec == 0, f"산출물 {shared_rec}")
check("OPRM1 오피오이드 7종·진정제 0종",
      oprm1 is not None and oprm1["n_opioid"] == "7" and oprm1["n_sedative"] == "0"
      and "7 opioids" in F,
      f"산출물 {oprm1['n_opioid']}/{oprm1['n_sedative']}" if oprm1 else "행 없음")
check("GABRA1 진정제 4종·오피오이드 0종",
      gabra1 is not None and gabra1["n_sedative"] == "4"
      and gabra1["n_opioid"] == "0" and "4 sedatives" in F,
      f"산출물 {gabra1['n_opioid']}/{gabra1['n_sedative']}" if gabra1 else "행 없음")

dc = read(ROOT / "experiment" / "table_direction_check.csv")
disc = sum(int(r["discordant"]) for r in dc)
conc = sum(int(r["concordant"]) for r in dc)
und = sum(int(r["undetermined"]) for r in dc)
check("방향 불일치 37건", disc == 37 and "37 of 241" in F, f"산출물 {disc}")
check("방향 일치 138건", conc == 138 and "138" in F, f"산출물 {conc}")
check("판정 불가 66건", und == 66 and "66" in F, f"산출물 {und}")
check("불일치 쌍 20/160", sum(1 for r in dc if int(r["discordant"]) > 0) == 20
      and "20 of the 160" in F, f"산출물 {sum(1 for r in dc if int(r['discordant']) > 0)}")

check("F03 노드 61개", len(read(ROOT / "experiment" / "table_psychiatric_nodes.csv")) == 61
      and "| 61 |" in F)
pp = read(ROOT / "experiment" / "table_psychiatric_pairs.csv")
check("정신질환 노드를 공유하는 쌍 350",
      sum(1 for r in pp if int(r["shared_F03"]) > 0) == 350 and "350 of the 4,453" in F,
      f"산출물 {sum(1 for r in pp if int(r['shared_F03']) > 0)}")
sel = next(r for r in pp if r["opioid"] == "FENTANYL" and r["sedative"] == "MIDAZOLAM")
check("지목된 쌍 F03 5 / C10 18 / 그 외 16",
      (sel["shared_F03"], sel["shared_C10"], sel["shared_other"]) == ("5", "18", "16"),
      f"산출물 {sel['shared_F03']}/{sel['shared_C10']}/{sel['shared_other']}")

# 563 / 167 / 353 은 어느 표에도 없으므로 원본에서 독립적으로 다시 센다.
# 스킬의 숫자를 같은 코드로 재확인하면 검산이 아니다.
tree = {t["DiseaseID"]: t for t in read(ROOT / "data" / "coverage" / "ctd_disease_tree.csv")}
axis = {a["compound_id"] for a in read(ROOT / "experiment" / "grid_axes.csv")
        if a["axis"] in ("opioid", "sedative")}
nodes = set()
with io.open(ROOT / "data" / "coverage" / "ctd_chem_disease.csv",
             encoding="utf-8-sig", newline="") as fh:
    for r in csv.DictReader(fh):
        if r["compound_id"] in axis and "marker/mechanism" in {
                t.strip() for t in (r["DirectEvidence"] or "").split("|")}:
            nodes.add(r["DiseaseID"])
n_f03 = sum(1 for n in nodes if tree.get(n, {}).get("is_F03_mental") == "1")
n_c10 = sum(1 for n in nodes if tree.get(n, {}).get("is_C10_nervous") == "1")
n_nei = sum(1 for n in nodes if tree.get(n, {}).get("is_F03_mental") != "1"
            and tree.get(n, {}).get("is_C10_nervous") != "1")
check("질환 노드 563개 (원본 재계산)", len(nodes) == 563 and "563" in F, f"재계산 {len(nodes)}")
check("C10 167개 (원본 재계산)", n_c10 == 167 and "167" in F, f"재계산 {n_c10}")
check("어느 쪽도 아님 353개 (원본 재계산)", n_nei == 353 and "353" in F, f"재계산 {n_nei}")
check("F03 61개 (원본 재계산)", n_f03 == 61, f"재계산 {n_f03}")

print("\n=== 4. 공지가 요구한 것이 스킬에 들어 있는가 ===")
S = text["SKILL.md"]
for want, label in [("solar-pro-4", "모델명 solar-pro-4"),
                    ("reasoning_effort: high", "추론 수준 high"),
                    ("English", "영문 지정"),
                    ("20 pages", "20쪽 상한")]:
    check(label, want in S)
check("안전 문구", "Scope and safety" in text["SOURCES.md"])
check("CTD 인용 의무", "ctdbase.org" in text["SOURCES.md"])
check("외부 출처 3건", all(k in text["SOURCES.md"] for k in ("[S1]", "[S2]", "[S3]")))
check("결론 C1–C9 고정", all(f"**[C{i}]**" in F for i in range(1, 10)))

# 재현하는 쪽은 "스킬 사용해서 보고서 써줘" 한 줄만 던진다. 그 한 줄이 통하려면
# 모델이 skill/SKILL.md 를 스스로 찾아야 하고, 스킬 안에 절대경로가 없어야 한다.
print("\n=== 5. 한 줄 지시로 스킬에 도달하는가 ===")
agents = ROOT / "AGENTS.md"
check("루트에 AGENTS.md", agents.exists())
if agents.exists():
    A = agents.read_text(encoding="utf-8")
    check("AGENTS.md 가 skill/SKILL.md 를 가리킨다", "skill/SKILL.md" in A)
    check("AGENTS.md 에 모델·추론 수준",
          "solar-pro-4" in A and "reasoning_effort: high" in A)
check("README 가 skill/SKILL.md 를 가리킨다",
      "skill/SKILL.md" in (ROOT / "README.md").read_text(encoding="utf-8"))
check("SKILL.md 에 스킬 머리말(name/description)",
      S.startswith("---") and "\nname:" in S[:400] and "\ndescription:" in S[:400])

# 절대경로가 하나라도 박혀 있으면 다른 기계에서 그대로 깨진다.
ABS = re.compile(r"[A-Za-z]:\\\\|[A-Za-z]:[\\/]Users|(?<![\w.])/home/|(?<![\w.])/Users/")
abs_hits = []
for name in sorted(text) + ["AGENTS.md"]:
    body = text[name] if name in text else A
    for i, ln in enumerate(body.splitlines(), 1):
        if ABS.search(ln):
            abs_hits.append(f"{name}:{i}")
check("스킬·AGENTS 에 절대경로 없음", not abs_hits,
      ", ".join(abs_hits) if abs_hits else "0건 — 전부 저장소 상대경로")

# 스킬만 보면 놓친다. data/ 와 experiment/ 의 파이썬도 남의 기계에서 돌아야 한다.
# 실제로 data/coverage/fetch_ctd.py 에 캐시 경로가 절대경로로 박혀 있었고,
# 스킬만 훑던 위 검사는 그것을 보지 못했다. 검사 범위가 결함이었던 것이다.
code_hits = []
for sub in ("data", "experiment", "report"):
    d = ROOT / sub
    if not d.is_dir():
        continue
    for py in sorted(d.rglob("*.py")):
        for i, ln in enumerate(py.read_text(encoding="utf-8").splitlines(), 1):
            if ABS.search(ln):
                code_hits.append(f"{py.relative_to(ROOT).as_posix()}:{i}")
check("data·experiment·report 의 파이썬에 절대경로 없음", not code_hits,
      ", ".join(code_hits) if code_hits
      else "0건 — 전부 __file__ 기준 상대경로")

print("\n" + ("=" * 56))
print(f"결과: {'PASS — 모든 검사 통과' if not fail else 'FAIL ' + str(len(fail)) + '건 — ' + ', '.join(fail)}")
sys.exit(1 if fail else 0)
