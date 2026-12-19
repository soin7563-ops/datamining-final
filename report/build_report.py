"""report/report.md -> report/report.docx

pandoc 으로 변환한다. 변환 전에 check_report.py 를 돌려 통과 여부를 알려 주되,
변환 자체는 막지 않는다. 어긋난 보고서라도 눈으로 봐야 어디를 고칠지 정해진다.

사용법
  python report/build_report.py            보고서 변환
  python report/build_report.py --strict   검사 실패 시 변환하지 않음
"""
import pathlib
import shutil
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = pathlib.Path(__file__).resolve().parents[1]
REP = ROOT / "report"
MD, DOCX = REP / "report.md", REP / "report.docx"
STRICT = "--strict" in sys.argv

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
print(f"\n완료: {DOCX}  ({kb:,.0f} KB)")
print("Word 로 열어 쪽수를 확인한다. 20쪽을 넘으면 보고서가 아니라 skill/ 을 고친다.")
if r.returncode:
    print("\n주의: 검사에서 위반이 나왔다. 위 목록을 보고 skill/ 을 고친 뒤 재생성할 것.")
