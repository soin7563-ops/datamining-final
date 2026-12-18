"""1단계 — INCB_PubChem_대조표.xlsx 를 분석용 마스터 목록 2종으로 정규화한다.

출력
  data/incb_all_rows.csv    373행 전체 (원문 추적용, 행 단위 보존)
  data/incb_compounds.csv   고유 화합물 단위 (CID 기준 중복 제거)

규칙
  - 원문 값을 바꾸지 않는다. 판정은 별도 열로 추가한다.
  - CID가 없는 행은 사유를 entry_type 으로 분류한다. '없음'을 '미등록'으로 쓰지 않는다.
  - 모든 행에 출처와 조회일을 남긴다.

실행
  python data/build_master.py [대조표.xlsx 경로]
  경로를 주지 않으면 data/source/ 아래에서 찾는다.
"""
import pathlib
import sys

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "data"
FNAME = "INCB_PubChem_대조표.xlsx"

if len(sys.argv) > 1:
    SRC = pathlib.Path(sys.argv[1])
else:
    for cand in (OUT / "source" / FNAME, pathlib.Path.home() / "Downloads" / FNAME):
        if cand.exists():
            SRC = cand
            break
    else:
        sys.exit(f"대조표를 찾지 못했습니다. '{OUT/'source'/FNAME}' 에 두거나 "
                 f"경로를 인자로 주세요.")
print(f"원본: {SRC}")

WORKBOOK_DATE = "2026-10-31"   # 대조표 작성일 (출처및방법 시트 기재)
ACCESSED = "2026-12-17"        # 우리가 이 파일을 읽은 날

SHEETS = {
    "Yellow List (마약)": ("yellow", "narcotic",
                         "INCB Yellow List 65th ed. (2026-07)",
                         "https://www.incb.org/incb/en/narcotic-drugs/Yellowlist/yellow-list.html"),
    "Green List (향정신)": ("green", "psychotropic",
                          "INCB Green List 36th ed. (2025)",
                          "https://www.incb.org/incb/en/psychotropics/green-list.html"),
}

REN = {
    "IDS 코드": "ids_code", "스케줄": "schedule", "약물명(일반명/INN)": "name_inn",
    "기타명(다른 일반명)": "name_other", "CAS Number (INCB 기재)": "cas_incb",
    "화학명 (INCB 원문)": "chem_name_incb", "원본 PDF 페이지": "pdf_page",
    "IUPAC명 (PubChem)": "iupac_pubchem", "분자식": "formula", "분자량": "mw",
    "SMILES (Isomeric)": "smiles", "InChIKey": "inchikey", "InChI": "inchi",
    "CID": "cid", "PubChem 링크": "pubchem_url",
    "조회 방법 (참고 등급)": "lookup_grade", "조회 키": "lookup_key", "검토 사항": "review_note",
}

# 식물·천연혼합물 항목. 단일 구조로 표현할 수 없다.
PLANTS = {"CANNABIS", "COCA LEAF", "OPIUM3", "CONCENTRATE OF POPPY STRAW",
          "CANNABIS RESIN, EXTRACTS AND TINCTURES"}


def classify(row):
    """CID가 없는 행이 '왜' 없는지 분류한다."""
    if pd.notna(row["cid"]):
        return "compound"
    name = str(row["name_inn"]).strip().upper()
    ids = str(row["ids_code"]).strip().upper()
    if name in PLANTS:
        return "plant_or_natural_mixture"
    if name.startswith("CPS "):
        return "statistical_reporting_code"
    if ids.startswith("NX ") or "+" in name:
        return "calculated_combination_code"
    return "unresolved_lookup"


frames = []
for sheet, (lst, cls, cite, url) in SHEETS.items():
    df = pd.read_excel(SRC, sheet_name=sheet, dtype=str, engine="openpyxl").rename(columns=REN)
    df.insert(0, "list", lst)
    df.insert(1, "control_class", cls)
    df["source_citation"] = cite
    df["source_url"] = url
    df["workbook_date"] = WORKBOOK_DATE
    df["accessed"] = ACCESSED
    df["entry_type"] = df.apply(classify, axis=1)
    frames.append(df)

allrows = pd.concat(frames, ignore_index=True)
allrows["row_id"] = [f"R{i:03d}" for i in range(1, len(allrows) + 1)]
allrows["structure_verified"] = "not_verified"   # 어떤 행도 전문가 검증 완료가 아님
allrows["flag_unresolved_structure"] = allrows["review_note"].notna()

cols = ["row_id", "list", "control_class", "ids_code", "schedule", "name_inn", "name_other",
        "cas_incb", "chem_name_incb", "pdf_page", "entry_type", "cid", "inchikey", "smiles",
        "formula", "mw", "iupac_pubchem", "lookup_grade", "lookup_key",
        "flag_unresolved_structure", "review_note", "structure_verified",
        "pubchem_url", "source_citation", "source_url", "workbook_date", "accessed"]
allrows[cols].to_csv(OUT / "incb_all_rows.csv", index=False, encoding="utf-8-sig")

# ---- 화합물 단위 집계 -----------------------------------------------------------
cp = allrows[allrows["entry_type"] == "compound"].copy()


def join_unique(s):
    return ";".join(dict.fromkeys(x for x in s if pd.notna(x) and str(x).strip()))


def pick_name(s):
    """대표 이름 고르기.

    단순히 알파벳 순 첫 항목을 쓰면 안 된다. CID 16078 은 세 행이 합쳐지는데
    (CANNABIS RESIN... / TETRAHYDRO-CANNABINOL / delta-9-THC...), 알파벳 순으로는
    혼합물 이름인 'CANNABIS RESIN, EXTRACTS and TINCTURES' 가 뽑혀
    실체(delta-9-THC)와 다른 이름이 대표가 된다.
    혼합물·식물 이름을 먼저 제외하고 고른다.
    """
    names = sorted(set(x for x in s if pd.notna(x) and str(x).strip()))
    single = [n for n in names if n.strip().upper() not in PLANTS]
    return (single or names)[0]


def dropped_mixture_name(s):
    """대표명에서 제외한 혼합물 이름이 있으면 적어 둔다 (추적용)."""
    names = sorted(set(x for x in s if pd.notna(x) and str(x).strip()))
    mixed = [n for n in names if n.strip().upper() in PLANTS]
    return ";".join(mixed) if mixed and len(names) > len(mixed) else ""


comp = (cp.groupby("cid", as_index=False)
          .agg(name_inn=("name_inn", pick_name),
               mixture_name_in_source=("name_inn", dropped_mixture_name),
               all_names=("name_inn", join_unique),
               lists=("list", join_unique),
               control_classes=("control_class", join_unique),
               ids_codes=("ids_code", join_unique),
               schedules=("schedule", join_unique),
               n_rows=("row_id", "size"),
               row_ids=("row_id", join_unique),
               cas_incb=("cas_incb", join_unique),
               inchikey=("inchikey", "first"),
               smiles=("smiles", "first"),
               formula=("formula", "first"),
               mw=("mw", "first"),
               lookup_grade=("lookup_grade", join_unique),
               flag_unresolved_structure=("flag_unresolved_structure", "any"),
               review_note=("review_note", join_unique),
               pubchem_url=("pubchem_url", "first"),
               accessed=("accessed", "first")))
# compound_id 는 CID 순서로 배정한다.
# 이름 순으로 매기면 대표명 규칙을 손볼 때마다 번호가 통째로 밀려
# 이미 만들어 둔 커버리지·CTD 결과가 전부 어긋난다. CID는 바뀌지 않는다.
comp = comp.sort_values("cid", key=lambda s: s.astype("int64")).reset_index(drop=True)
comp.insert(0, "compound_id", [f"C{i:03d}" for i in range(1, len(comp) + 1)])
comp = comp.sort_values("name_inn")        # 사람이 읽기 좋게 이름 순으로 저장
comp.to_csv(OUT / "incb_compounds.csv", index=False, encoding="utf-8-sig")

# ---- 요약 -----------------------------------------------------------------------
print(f"\n저장 위치: {OUT}")
print(f"incb_all_rows.csv   {len(allrows)} 행")
print(allrows["entry_type"].value_counts().to_string())
print(f"\nincb_compounds.csv  {len(comp)} 종 (CID 기준 고유)")
print("  목록 분포:", comp["lists"].value_counts().to_dict())
print("  구조 미확정 표시:", int(comp["flag_unresolved_structure"].sum()), "종")

mix = comp[comp["mixture_name_in_source"] != ""]
print(f"\n  원문에 혼합물 이름이 함께 붙어 있어 대표명에서 제외한 건: {len(mix)}종")
for _, r in mix.iterrows():
    print(f"    {r['compound_id']}  대표명={r['name_inn']}")
    print(f"           제외한 이름={r['mixture_name_in_source']}")

multi = comp[comp["n_rows"] > 1]
print(f"\n  여러 행에 걸친 화합물: {len(multi)}종")
