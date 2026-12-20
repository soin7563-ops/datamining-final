"""report/report.md -> report/report.docx -> report/report.pdf

pandoc 으로 DOCX 를 만들고, Word 가 있으면 PDF 까지 만든 뒤 쪽수를 세어 준다.
변환 전에 check_report.py 를 돌려 통과 여부를 알려 주되, 변환 자체는 막지 않는다.
어긋난 보고서라도 눈으로 봐야 어디를 고칠지 정해진다.

왜 Word 를 거치는가
  공지는 제출물을 docx 또는 pdf 로 받는다. 이 컴퓨터의 pandoc 은 pdf 출력 형식을
  알지만 LaTeX 엔진(pdflatex·xelatex·tectonic)도 wkhtmltopdf·weasyprint 도 깔려
  있지 않아 직접 PDF 를 만들지 못한다. 설치돼 있는 Word 로 DOCX 를 열어 내보낸다.
  변환은 AI 크레딧을 쓰지 않는다.

쪽수를 왜 여기서 세는가
  20쪽 상한은 공지의 하드 조건인데, 지금까지는 "Word 로 열어서 확인하라"였다.
  사람이 잊으면 그대로 넘어간다. Word 가 세어 주는 값을 받아 상한을 넘으면
  경고한다. 넘었을 때 고칠 곳은 보고서 본문이 아니라 skill/ 이다 (배점 4).

사용법
  python report/build_report.py             DOCX + PDF
  python report/build_report.py --strict    검사 실패 시 변환하지 않음
  python report/build_report.py --no-pdf    DOCX 까지만
"""
import pathlib
import re
import shutil
import struct
import subprocess
import sys
import tempfile

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = pathlib.Path(__file__).resolve().parents[1]
REP = ROOT / "report"
MD, DOCX, PDF = REP / "report.md", REP / "report.docx", REP / "report.pdf"
STRICT = "--strict" in sys.argv
WANT_PDF = "--no-pdf" not in sys.argv
PAGE_CAP = 20                   # 공지: 보고서 최대 20장

if not MD.exists():
    sys.exit(f"보고서가 없다: {MD}")

print("=== 먼저 검사 ===")
r = subprocess.run([sys.executable, "-I", str(REP / "check_report.py")],
                   cwd=ROOT, text=True, encoding="utf-8", errors="replace",
                   capture_output=True)
print(r.stdout.rstrip())
if r.stderr.strip():
    print(r.stderr.rstrip())
if r.returncode and STRICT:
    sys.exit("\n--strict: 검사를 통과하지 못해 변환하지 않는다.")

pandoc = shutil.which("pandoc")
if not pandoc:
    sys.exit("pandoc 을 찾지 못했다. conda install -c conda-forge pandoc")

# ---- 그림 높이 상한 — 글은 건드리지 않고 쪽수만 줄인다 -------------------------------
# pandoc 은 그림을 본문 폭(약 5.83인치)에 맞춰 늘린다. 세로로 긴 그림일수록 키가
# 커지고, 페이지 하단에 안 들어가면 통째로 다음 장으로 밀리며 흰 여백을 남긴다.
# 측정값: 그대로 20쪽 / 상한 4.6인치 19쪽 / 4.0인치 18쪽 / 3.5인치 17쪽 / 3.0인치 16쪽.
#
# 4.0 을 고른 이유는 가독성이 분량보다 비싸기 때문이다 (배점 3 은 20점, 분량은
# 동점일 때의 가산점). 이 값에서는 세로로 긴 그림 6장만 줄고, 격자 히트맵과
# 연결 구조도처럼 정보가 빽빽한 그림은 본문 폭 그대로 남는다.
#
# 이것은 보고서 본문 수정이 아니다. 단어는 하나도 바뀌지 않고, 변환할 때 그림에
# 폭을 지정할 뿐이다. 서식은 공지가 자유로 두었고, 이 스크립트는 저장소에 있으므로
# 재현하는 쪽에서도 같은 치수가 나온다.
MAX_FIG_H = 4.0                 # inch
TEXT_W = 5.83                   # inch — pandoc 기본 서식의 본문 폭 (실측)


def png_px(p):
    """PNG 의 픽셀 크기. IHDR 은 항상 같은 자리에 있다."""
    return struct.unpack(">II", pathlib.Path(p).read_bytes()[16:24])


def size_figures(md_text):
    n = [0]

    def one(m):
        if m.group(0).rstrip().endswith("}"):      # 이미 폭이 지정돼 있으면 둔다
            return m.group(0)
        try:
            w, h = png_px((REP / m.group(2)).resolve())
        except Exception:
            return m.group(0)
        wide = min(TEXT_W, MAX_FIG_H * w / h)
        if wide >= TEXT_W - 0.01:                  # 줄일 필요가 없는 그림
            return m.group(0)
        n[0] += 1
        return f"{m.group(0)}{{width={wide:.2f}in}}"

    out = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", one, md_text)
    return out, n[0]


sized, n_sized = size_figures(MD.read_text(encoding="utf-8"))
# 임시 파일은 report/ 안에 둔다. 그림 경로가 ../experiment/... 이라서 위치가 중요하다.
SRC = REP / ".report.sized.md"
SRC.write_text(sized, encoding="utf-8")

print(f"\n=== 변환 ===\n  pandoc: {pandoc}")
print(f"  그림 높이 상한 {MAX_FIG_H}인치 — {n_sized}장 축소")
cmd = [pandoc, str(SRC), "-o", str(DOCX),
       # +attributes 가 있어야 {width=...} 를 읽는다. 맨 gfm 은 조용히 무시한다.
       "--from", "gfm+attributes",
       "--resource-path", f"{REP}{';' if sys.platform == 'win32' else ':'}{ROOT}",
       "--standalone"]
ref = REP / "reference.docx"            # 있으면 서식 틀로 쓴다
if ref.exists():
    cmd += ["--reference-doc", str(ref)]
    print(f"  서식 틀: {ref.name}")

p = subprocess.run(cmd, text=True, encoding="utf-8", errors="replace",
                   capture_output=True)
SRC.unlink(missing_ok=True)
if p.returncode:
    print(p.stdout)
    sys.exit(f"pandoc 실패:\n{p.stderr}")
if p.stderr.strip():
    print(f"  pandoc 경고: {p.stderr.strip()}")

kb = DOCX.stat().st_size / 1024
print(f"  DOCX: {DOCX}  ({kb:,.0f} KB)")

# ---- PDF 와 쪽수 — Word COM ---------------------------------------------------------
# wdFormatPDF = 17, wdStatisticPages = 2. 문서는 읽기 전용으로 열어 원본을 건드리지
# 않는다. Word 가 없거나 COM 이 막혀 있으면 DOCX 까지만 하고 조용히 끝낸다.
PS = r"""
$ErrorActionPreference = 'Stop'
$word = $null
try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $doc = $word.Documents.Open('%DOCX%', $false, $true)
    $doc.SaveAs([ref]'%PDF%', [ref]17)
    $doc.Repaginate()
    Write-Output ("PAGES=" + $doc.ComputeStatistics(2))
    $doc.Close($false)
} finally {
    if ($word) { $word.Quit() }
}
"""

pages = None
if WANT_PDF and sys.platform == "win32":
    print("\n=== PDF (Word) ===")
    script = PS.replace("%DOCX%", str(DOCX)).replace("%PDF%", str(PDF))
    with tempfile.NamedTemporaryFile("w", suffix=".ps1", delete=False,
                                     encoding="utf-8-sig") as fh:
        fh.write(script)
        ps1 = fh.name
    w = subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive",
                        "-ExecutionPolicy", "Bypass", "-File", ps1],
                       text=True, encoding="utf-8", errors="replace",
                       capture_output=True)
    pathlib.Path(ps1).unlink(missing_ok=True)
    if w.returncode or not PDF.exists():
        print("  Word 변환 실패 — DOCX 까지만 만들었다.")
        print("  " + (w.stderr.strip().splitlines() or ["(메시지 없음)"])[0])
    else:
        for line in w.stdout.splitlines():
            if line.startswith("PAGES="):
                pages = int(line.split("=", 1)[1])
        print(f"  PDF: {PDF}  ({PDF.stat().st_size/1024:,.0f} KB)")
elif WANT_PDF:
    print("\nPDF 는 Word 가 있는 Windows 에서만 만든다. DOCX 까지만 만들었다.")

print()
if pages is None:
    print(f"쪽수를 세지 못했다. Word 로 열어 확인한다 (상한 {PAGE_CAP}쪽).")
elif pages > PAGE_CAP:
    print(f"!! {pages}쪽 — 상한 {PAGE_CAP}쪽을 넘었다. "
          f"고칠 곳은 보고서 본문이 아니라 skill/ 의 분량 지시다 (배점 4).")
else:
    print(f"{pages}쪽 / 상한 {PAGE_CAP}쪽.")
if r.returncode:
    print("\n주의: 검사에서 위반이 나왔다. 위 목록을 보고 skill/ 을 고친 뒤 재생성할 것.")
