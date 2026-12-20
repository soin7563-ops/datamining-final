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
import shutil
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

print(f"\n=== 변환 ===\n  pandoc: {pandoc}")
cmd = [pandoc, str(MD), "-o", str(DOCX),
       "--from", "gfm",                 # 표가 GitHub 문법이다
       "--resource-path", f"{REP}{';' if sys.platform == 'win32' else ':'}{ROOT}",
       "--standalone"]
ref = REP / "reference.docx"            # 있으면 서식 틀로 쓴다
if ref.exists():
    cmd += ["--reference-doc", str(ref)]
    print(f"  서식 틀: {ref.name}")

p = subprocess.run(cmd, text=True, encoding="utf-8", errors="replace",
                   capture_output=True)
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
