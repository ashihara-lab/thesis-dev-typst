"""Exercise the documented student workflow in an isolated, non-ASCII path.

Reuse already verified downloads from this CI runner, but do not copy its build
outputs or modify the real source tree. No Zotero/VS Code GUI is simulated.
"""
from __future__ import annotations
import hashlib
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]

def compact(text):
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", text or ""))

def extracted(path):
    return "".join(compact(page.extract_text()) for page in PdfReader(path).pages)

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def replace_once(path, before, after):
    value = path.read_text(encoding="utf-8")
    assert value.count(before) == 1, (path, before)
    path.write_text(value.replace(before, after, 1), encoding="utf-8")

def run(root, *args, expect_success=True):
    result = subprocess.run(
        [sys.executable, str(root / "tools/project.py"), *args],
        cwd=root, capture_output=True, timeout=120,
    )
    sys.stdout.buffer.write(result.stdout)
    sys.stdout.buffer.flush()
    sys.stderr.buffer.write(result.stderr)
    sys.stderr.buffer.flush()
    assert (result.returncode == 0) == expect_success, (args, result.returncode)
    return result

def check_size(path, width, height):
    pages = PdfReader(path).pages
    assert len(pages) == 1, (path, len(pages))
    box = pages[0].mediabox
    assert abs(float(box.width) * 25.4 / 72 - width) < 0.1, path
    assert abs(float(box.height) * 25.4 / 72 - height) < 0.1, path

def main():
    with tempfile.TemporaryDirectory(prefix="typst-student-") as temporary:
        root = Path(temporary) / "学位論文 student draft"
        root.mkdir()
        for name in ("src", "tools", ".tools", "fonts"):
            shutil.copytree(ROOT / name, root / name)
        for name in ("toolchain.json", "toolchain-checksums.json"):
            shutil.copy2(ROOT / name, root / name)
        assert not (root / "build").exists()
        run(root, "init")
        build = root / "build"
        guide_hash = digest(build / "guide.pdf")
        initial_hash = digest(build / "thesis.pdf")
        assert "博士論文" in extracted(build / "thesis.pdf")

        # Edit only the documented manuscript paths.
        src = root / "src"
        meta = src / "metadata.typ"
        replace_once(meta, '#let degree-type = "doctor"', '#let degree-type = "master"')
        replace_once(meta, 'title: [論文タイトル]', 'title: [分光試験]')
        replace_once(meta, 'english-title: [Thesis Title]', 'english-title: [Optical Test]')
        replace_once(meta, 'author: "著者名"', 'author: "Test Author"')
        replace_once(meta, 'spine-width: 12mm', 'spine-width: 16mm')
        replace_once(meta, 'bleed: 0mm', 'bleed: 2mm')
        new_chapter = src / "chapters/06-extra-experiment.typ"
        shutil.copy2(src / "templates/chapter.typ", new_chapter)
        replace_once(new_chapter, '章のタイトル <chap-new>', '実験検証 <chap-experiment>')
        added = """$ x = 3 $ <eq-experiment>

#figure(image("../figures/student.svg", width: 40%), caption: [試験図]) <fig-experiment>
#figure(table(columns: 2, [A], [B], [1], [2]), caption: [試験表]) <tab-experiment>

Equation check: #ref(<eq-theory>, supplement: none).
Local equation: #ref(<eq-experiment>, supplement: none).
Local figure: #ref(<fig-experiment>, supplement: none).
Local table: #ref(<tab-experiment>, supplement: none).

Reference: @studentfixture2026.
"""
        replace_once(new_chapter, "\n]\n", "\n" + added + "\n]\n")
        shutil.copy2(src / "guide/assets/optics-demo.svg", src / "figures/student.svg")
        new_appendix = src / "backmatter/appendix-c.typ"
        shutil.copy2(src / "templates/appendix.typ", new_appendix)
        replace_once(new_appendix, '付録のタイトル <app-new>', '追加検証 <app-second>')
        with new_appendix.open("a", encoding="utf-8") as stream:
            stream.write("\n$ y = 2 $ <eq-appendix-b>\n\nAppendix check: #ref(<eq-appendix-b>, supplement: none).\n")
        main = src / "main.typ"
        replace_once(main, '#conclusion', '#conclusion\n  #import "chapters/06-extra-experiment.typ": chapter-body as extra-experiment\n  #extra-experiment')
        replace_once(main, '#include "backmatter/appendix-b.typ"', '#include "backmatter/appendix-b.typ"\n  #include "backmatter/appendix-c.typ"')
        bib = src / "references/references.bib"
        with bib.open("a", encoding="utf-8") as stream:
            stream.write("\n@article{studentfixture2026, author={Test, Author}, title={Student Workflow Fixture}, journaltitle={Fixture Journal}, date={2026}}\n")

        run(root, "build", "--strict")
        assert digest(build / "guide.pdf") == guide_hash, "Editing thesis changed independent guide"
        assert digest(build / "thesis.pdf") != initial_hash, "Thesis did not update"
        thesis = extracted(build / "thesis.pdf")
        for expected in ("修士論文", "分光試験", "OpticalTest", "TestAuthor", "実験検証",
                         "Equationcheck:(2.1)", "Localequation:(6.1)",
                         "Localfigure:6.1", "Localtable:6.1", "Appendixcheck:(C.1)",
                         "StudentWorkflowFixture"):
            assert expected in thesis, f"Missing rendered content: {expected}"
        assert "博士論文" not in thesis
        for name in ("cover.pdf", "spine.pdf"):
            text = extracted(build / name)
            for expected in ("分光試験", "OpticalTest", "TestAuthor"):
                assert expected in text, (name, expected)
        check_size(build / "cover.pdf", 214, 301)
        check_size(build / "spine.pdf", 20, 301)

        # A broken citation must produce a nonzero strict build; repair it and
        # verify the identical manuscript is reproducible afterwards.
        good_hash = digest(build / "thesis.pdf")
        replace_once(new_chapter, "@studentfixture2026", "@missingfixture2026")
        failure = run(root, "build", "thesis", "--strict", expect_success=False)
        assert b"missingfixture2026" in failure.stderr, "Unexpected failure reason"
        replace_once(new_chapter, "@missingfixture2026", "@studentfixture2026")
        run(root, "build", "thesis", "--strict")
        assert digest(build / "thesis.pdf") == good_hash
        print("Student workflow passed: init, master metadata, new chapter/appendix, figure, citation, binding, failure and recovery.")

if __name__ == "__main__":
    main()
