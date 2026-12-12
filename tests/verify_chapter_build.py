"""Exercise separate chapter builds, including citation and isolation cases."""
from pathlib import Path
import hashlib
import re
import subprocess
import sys
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
def run(path, ok=True):
    result = subprocess.run([sys.executable, str(ROOT/"tools/project.py"), "chapter", "--file", str(path)], cwd=ROOT, capture_output=True, timeout=120)
    sys.stdout.buffer.write(result.stdout)
    sys.stderr.buffer.write(result.stderr)
    assert (result.returncode == 0) == ok, result.returncode
    return result

def text(path):
    return re.sub(r"\s+", "", "".join(p.extract_text() or "" for p in PdfReader(path).pages))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

thesis = ROOT/"build/thesis.pdf"
before = sha(thesis)
out = ROOT/"build/chapters"
run(ROOT/"src/chapters/01-introduction.typ")
intro = text(out/"01-introduction.pdf")
assert "序論" in intro and "[1]" in intro
assert "参考文献" in intro
assert "密度演算子" not in intro
run(ROOT/"src/chapters/02-theory.typ")
theory = text(out/"02-theory.pdf")
assert "理論" in theory and "(1.1)" in theory
assert "序論" not in theory
for filename, heading in (("03-experiment.typ", "実験方法"),
                          ("04-results.typ", "結果と考察"),
                          ("05-conclusion.typ", "結論")):
    run(ROOT/"src/chapters"/filename)
    assert heading in text(out/Path(filename).with_suffix(".pdf"))
assert sha(thesis) == before, "Chapter build changed final thesis PDF"
run(ROOT/"src/main.typ", ok=False)
# A chapter with a missing cross-chapter reference must fail clearly.
fixture = ROOT/"src/chapters/temporary-crossref-test.typ"
assert not fixture.exists()
try:
    fixture.write_text('#import "../template/chapter-preview.typ": chapter-preview\n#let chapter-body = [\n= Standalone fixture\n\n@eq-theory\n]\n#chapter-preview(chapter-body)\n', encoding="utf-8")
    failed = run(fixture, ok=False)
    assert b"eq-theory" in failed.stderr
    assert not (out/"temporary-crossref-test.pdf").exists()
finally:
    fixture.unlink(missing_ok=True)
print("Standalone chapter builds, shared bibliography, local numbering and failure handling passed.")
