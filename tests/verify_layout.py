"""Inspect final PDF media boxes, page labels/text and rendered references."""
from pathlib import Path
import re
import unicodedata
from pypdf import PdfReader

root = Path(__file__).resolve().parents[1] / "build"
def compact(text):
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", text))

def inspect_size(name, width_mm, height_mm, count=None):
    doc = PdfReader(root / name)
    if count is not None:
        assert len(doc.pages) == count, (name, len(doc.pages))
    for page in doc.pages:
        assert abs(float(page.mediabox.width) * 25.4 / 72 - width_mm) < 0.1, name
        assert abs(float(page.mediabox.height) * 25.4 / 72 - height_mm) < 0.1, name
    return doc

inspect_size("guide.pdf", 210, 297)
inspect_size("thesis.pdf", 210, 297)
inspect_size("cover.pdf", 210, 297, 1)
inspect_size("spine.pdf", 12, 297, 1)
doc = inspect_size("layout-output-test.pdf", 210, 297, 8)
pages = [p.extract_text() for p in doc.pages]
for index, page in enumerate(pages, 1):
    print(f"PAGE {index}: {compact(page)}")
assert "Frontmarkerone" in compact(pages[1])
assert "Frontmarkertwo" in compact(pages[2])
assert "Mainmarkerone" in compact(pages[3])
assert "Mainmarkertwo" in compact(pages[4])
assert "Mainmarkerthree" in compact(pages[5])
assert "Mainmarkerfour" in compact(pages[6])
# Opening page: heading occurs once (no duplicate running header).
assert compact(pages[3]).count("FIRSTCHAPTER") == 1
assert "FIRSTCHAPTER" in compact(pages[4]), "Missing even-page running header"
# Heading on the same page is repeated in the odd-page header.
assert compact(pages[5]).count("SECTIONHEADER") >= 2
assert compact(pages[6]).count("SECONDCHAPTER") == 1
# Locate literal printed footer numbers without relying on PDF page-label support.
for index, expected in enumerate(("i", "ii", "1", "2", "3", "4", "5"), 1):
    lines = [line.strip() for line in pages[index].splitlines()]
    assert expected in lines, (index, expected, lines)
for expected in ("1.1", "2.1"):
    assert expected in compact(pages[6]), expected
# Cross-chapter references must use the target chapter, not the chapter
# of the referring text. Inspect the actual rendered PDF rather than counters.
for phrase, number in (
    ("Firstequation:", "1.1"), ("Secondequation:", "2.1"),
    ("Firstfigure:", "1.1"), ("Secondfigure:", "2.1"),
    ("Firsttable:", "1.1"), ("Secondtable:", "2.1"),
):
    assert re.search(re.escape(phrase) + r"[^.]{0,30}" + re.escape(number), compact(pages[6])), (phrase, number)
for phrase, number in (("Appendixequation:", "A.1"), ("Originalequation:", "1.1")):
    assert re.search(re.escape(phrase) + r"[^.]{0,30}" + re.escape(number), compact(pages[7])), (phrase, number)
print("PDF page geometry, visible page numbers, running headers and rendered reference checks passed.")
