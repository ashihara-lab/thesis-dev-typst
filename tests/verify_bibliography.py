"""Check rendered bibliography and citation text, not just compile success."""
from pathlib import Path
import re
import unicodedata
from pypdf import PdfReader

pdf = Path(__file__).resolve().parents[1] / "build/bibliography-test.pdf"
text = "\n".join(page.extract_text() for page in PdfReader(pdf).pages)
text = unicodedata.normalize("NFKC", text)
text = re.sub(r"\s+", " ", text)
print(text)
compact = re.sub(r"\s+", "", text).replace("–", "-").replace("−", "-").replace("—", "-")
for expected in (
    "First[1]", "Second[2]", "Third[3]", "Fourth[4]",
    "Cluster[1-3]", "Separated[1,4]", "Locator[2,p.7]",
    "ZetaCO2spectroscopy", "FixtureJournal", "https://doi.org/10.0000/fixture-zeta",
    "AlphaOpticalMethods", "BetaIRMethods", "GammaThesis", "FixtureUniversity",
    "2024", "Müller", "García",
):
    assert expected in compact, f"Missing expected output: {expected}"
for unexpected in ("hidden-url", "HIDDENABSTRACT", "hidden-file", "9780000000000", "UNUSEDCONTROL"):
    assert unexpected not in compact, f"Unexpected output: {unexpected}"
print("Bibliography rendered-output regression passed.")
