"""CTD 정적 일괄 리포트를 내려받는다. 원본은 저장소 밖(캐시)에 둔다.

저장소에는 필터링한 부분집합만 커밋한다 (공지: "데이터베이스 전체를 다운 받을 수는 없음").
CTD 이용 약관: 모든 간행물은 CTD를 인용해야 함 (ctdbase.org/about/legal.jsp).
"""
import hashlib, pathlib, sys, time, urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# 저장소 루트 기준으로 잡는다. 절대경로는 한 대의 컴퓨터에만 맞고,
# 저장소를 받아 다시 돌리는 쪽에서는 틀린 경로가 된다.
CACHE = pathlib.Path(__file__).resolve().parents[2] / ".cache" / "ctd"
CACHE.mkdir(parents=True, exist_ok=True)
BASE = "https://ctdbase.org/reports/"
UA = {"User-Agent": "coursework-data-collection/1.0"}
FILES = ["CTD_chemicals.tsv.gz",          # 10.5 MB  물질 사전(CAS 대조용)
         "CTD_chem_gene_ixns.tsv.gz",     # 43.7 MB  물질→유전자
         "CTD_chemicals_diseases.tsv.gz"] # 163.9 MB 물질→질환


def fetch(name):
    dest = CACHE / name
    url = BASE + name
    if dest.exists():
        print(f"  이미 있음: {name} ({dest.stat().st_size/1e6:.1f} MB)")
        return dest
    t0 = time.time()
    tmp = dest.with_suffix(dest.suffix + ".part")
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r, open(tmp, "wb") as f:
        total = int(r.headers.get("Content-Length") or 0)
        got = 0
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)
            got += len(chunk)
    tmp.replace(dest)
    h = hashlib.sha256(dest.read_bytes()).hexdigest()
    print(f"  받음: {name}  {got/1e6:.1f} MB  {time.time()-t0:.1f}s")
    print(f"        sha256={h}")
    return dest


print(f"저장 위치: {CACHE}")
lines = []
for n in FILES:
    p = fetch(n)
    lines.append(f"{n}\t{p.stat().st_size}\t{hashlib.sha256(p.read_bytes()).hexdigest()}")
    time.sleep(1)

(CACHE / "MANIFEST.tsv").write_text(
    "file\tbytes\tsha256\n" + "\n".join(lines) +
    f"\n# source={BASE}\n# retrieved=2026-12-18\n", encoding="utf-8")
print("\n완료. MANIFEST.tsv 기록함.")
