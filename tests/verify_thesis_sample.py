"""Check the expanded sample manuscript's rendered structure and references."""
from pathlib import Path
import re
import unicodedata
from pypdf import PdfReader

root = Path(__file__).resolve().parents[1]
doc = PdfReader(root / "build/thesis.pdf")
def compact(value):
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", value or ""))
pages = [compact(p.extract_text()) for p in doc.pages]
assert all(pages), "Unexpected empty page"
text = "".join(pages)
for item in ("要旨", "目次", "序論", "理論", "実験方法", "結果と考察",
             "結論", "謝辞", "参考文献", "補足理論", "補足データ",
             "透過吸収測定の模式図", "合成データ", "推定値ではない",
             "実測値ではない", "6.0"):
    assert item in text, item
for phrase, number in (("本文の", "2.4"),):
    assert re.search(re.escape(phrase) + r"[^。．]{0,30}" + re.escape(number), text), (phrase, number)
# Verify visible chapter-specific equation, figure and table numbers.
for number in ("(2.1)", "(2.4)", "(A.1)", "(B.1)", "3.1", "4.1"):
    assert number in text, number
print(f"Expanded thesis sample QA: {len(pages)} pages, five chapters, two appendices and rendered references passed.")
