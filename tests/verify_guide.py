"""Verify the independent guide contains all intended chapter headings."""
from pathlib import Path
import re
import unicodedata
from pypdf import PdfReader

root = Path(__file__).resolve().parents[1] / "build"
pdf = PdfReader(root / "guide.pdf")
def compact(value):
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", value))
pages = [compact(p.extract_text() or "") for p in pdf.pages]
assert all(pages), "Guide contains an empty page"
full = "".join(pages)
for name in (
    "執筆を始める", "組版の例", "物理学の記法と図表", "参考文献の管理",
    "論文を構成する", "組版と記法を変更する", "ビルド・トラブル対応・提出前確認",
    "提出前チェック", "SHA-256", "Gatekeeper", "RestrictedMode",
    "生成PDFを自動表示しない",
):
    assert name in full, f"Missing guide content: {name}"
print(f"Guide QA passed: {len(pdf.pages)} pages, all seven chapters and final checklist present.")
