"""CTD 매칭 역검증 — 이름으로 이은 연결을 구조 식별자로 확인하고, 어긋나면 버린다.

왜 필요한가
  INCB 목록에는 'PMA', 'DET', 'DOC', 'DMA', 'TMA', 'PMMA' 같은 두세 글자 약어가 있다.
  이 약어는 생물학·화학에서 전혀 다른 물질을 가리킨다.
      PMA  para-methoxyamphetamine  vs  Phenylmercuric Acetate (유기수은)
      DET  diethyltryptamine        vs  DEET (모기 기피제)
      DOC  dimethoxy-chloroamphet.  vs  Docetaxel (항암제)
      DMA  dimethoxyamphetamine     vs  Cacodylic Acid (비소 화합물)
      TMA  trimethoxyamphetamine    vs  trimellitic anhydride
      PMMA para-methoxymethamphet.  vs  Polymethyl Methacrylate (아크릴 수지)
  거르지 않으면 거짓 연결 약 3,900행이 섞이고, PMA가 유전자 기록 1위가 되어
  연구 대상 선정 자체가 틀어진다.

검증 절차
  1  CTD가 그 MeSH 항목에 CAS 또는 PubChem CID를 갖고 있으면 우리 값과 대조한다.
       같으면 verified, 다르면 conflict.
  2  CTD에 구조 식별자가 없으면, CTD가 쓴 물질 이름을 PubChem에 역조회해
       나오는 CID가 우리 CID와 같은지 본다 (back_check).
  3  어느 쪽으로도 확인되지 않으면 unconfirmed 로 남긴다.

판정
  verified / salt_or_stereo    -> 사용 (salt_or_stereo 는 표시해 둠)
  conflict / backcheck_failed  -> 제외
  unconfirmed                  -> 제외하되 목록에 남겨 보고서 한계에 적는다

주의: CTD의 표기에는 접두사가 붙는다. ChemicalID='MESH:D009020', PubChemCID='CID:3016'.
출력: ctd_chemical_map_verified.csv
"""
import gzip, json, pathlib, re, sys, time, urllib.error, urllib.parse, urllib.request
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = pathlib.Path(__file__).resolve().parents[2]
CACHE, OUT = ROOT / ".cache" / "ctd", ROOT / "data" / "coverage"
UA = {"User-Agent": "coursework-data-collection/1.0"}
strip = lambda s: str(s).split(":", 1)[-1].strip()


def rows(path):
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as f:
        header, in_fields = None, False
        for line in f:
            if line.startswith("#"):
                t = line.lstrip("#").strip()
                if in_fields and t:
                    header, in_fields = [c.strip() for c in t.split("\t")], False
                elif t.lower().startswith("fields"):
                    in_fields = True
                continue
            if header:
                yield dict(zip(header, line.rstrip("\n").split("\t")))


def pubchem_cids(name):
    """물질 이름 -> PubChem CID 목록. 찾지 못하면 빈 목록."""
    url = ("https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/"
           + urllib.parse.quote(name) + "/cids/JSON")
    for _ in range(2):
        time.sleep(0.8)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                return [str(c) for c in json.loads(r.read())["IdentifierList"]["CID"]]
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return []
        except Exception:
            time.sleep(2)
    return []


print("1) CTD 물질 사전 적재 …")
info = {}
for r in rows(CACHE / "CTD_chemicals.tsv.gz"):
    mid = strip(r.get("ChemicalID") or "")
    if mid:
        info[mid] = (r.get("ChemicalName", ""), r.get("CasRN", ""), r.get("PubChemCID", ""))
print(f"   {len(info):,}건")

mp = pd.read_csv(OUT / "ctd_chemical_map.csv", dtype=str).fillna("")
out, need_backcheck = [], []

print("\n2) 구조 식별자 대조 …")
for _, r in mp.iterrows():
    base = {"compound_id": r["compound_id"], "name_inn": r["name_inn"],
            "cid": r["cid"], "cas_incb": r["cas_incb"],
            "ctd_mesh_id": r["ctd_mesh_id"], "match_method": r["match_method"],
            "ctd_name": "", "verdict": "", "evidence": "", "use": False}
    if r["match_method"] == "unmatched":
        out.append({**base, "verdict": "unmatched", "evidence": "CTD에서 찾지 못함"})
        continue

    cname, ccas, ccid = info.get(r["ctd_mesh_id"], ("?", "", ""))
    base["ctd_name"] = cname
    ours_cid, ours_cas = r["cid"].strip(), r["cas_incb"].strip()
    ctd_cid = {strip(x) for x in ccid.split("|") if x.strip()}
    ctd_cas = {strip(x) for x in ccas.split("|") if x.strip()}

    if ours_cid and ctd_cid:
        if ours_cid in ctd_cid:
            out.append({**base, "verdict": "verified", "use": True,
                        "evidence": f"CID 일치 {ours_cid}"})
        else:
            out.append({**base, "verdict": "conflict",
                        "evidence": f"CID 우리={ours_cid} CTD={'|'.join(sorted(ctd_cid))}"})
    elif ours_cas and ctd_cas:
        if ours_cas in ctd_cas:
            out.append({**base, "verdict": "verified", "use": True,
                        "evidence": f"CAS 일치 {ours_cas}"})
        else:
            out.append({**base, "verdict": "conflict",
                        "evidence": f"CAS 우리={ours_cas} CTD={'|'.join(sorted(ctd_cas))}"})
    else:
        need_backcheck.append(base)

print(f"   즉시 판정 {len(out)}건, PubChem 역조회 필요 {len(need_backcheck)}건")

print("\n3) CTD 물질명을 PubChem에 역조회 …")
for i, base in enumerate(need_backcheck, 1):
    cands = pubchem_cids(base["ctd_name"]) if base["ctd_name"] else []
    ours = base["cid"].strip()
    if not cands:
        base.update(verdict="unconfirmed",
                    evidence=f"PubChem이 '{base['ctd_name']}'를 해석하지 못함")
    elif ours in cands:
        base.update(verdict="verified", use=True,
                    evidence=f"역조회 CID 일치 {ours}")
    else:
        base.update(verdict="backcheck_failed",
                    evidence=f"역조회 우리={ours} '{base['ctd_name']}'={','.join(cands[:3])}")
    out.append(base)
    if i % 10 == 0 or i == len(need_backcheck):
        print(f"   {i}/{len(need_backcheck)}")

df = pd.DataFrame(out).sort_values("compound_id")
df.to_csv(OUT / "ctd_chemical_map_verified.csv", index=False, encoding="utf-8-sig")

print("\n4) 판정 집계")
for k, v in df["verdict"].value_counts().items():
    print(f"   {k:<18} {v}")
print(f"\n   사용 가능 {int(df['use'].sum())}종 / {len(df)}종")

print("\n   제외된 건 (약어 충돌·다른 물질):")
for _, r in df[df["verdict"].isin(["conflict", "backcheck_failed"])].iterrows():
    print(f"     {r['compound_id']}  {str(r['name_inn'])[:30]:<32}"
          f" CTD='{str(r['ctd_name'])[:32]:<32}' {r['evidence']}")
