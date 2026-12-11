"""Compare the final PDF hashes from independent hosted runners."""
from pathlib import Path
import json
import sys

paths = sorted(Path(sys.argv[1]).glob("pdf-*/pdf-sha256.json"))
assert len(paths) == 3, f"Expected three manifests, found {paths}"
manifests = {p.parent.name: json.loads(p.read_text(encoding="utf-8")) for p in paths}
print(json.dumps(manifests, indent=2))
first = next(iter(manifests.values()))
assert all(value == first for value in manifests.values()), "Cross-platform PDF SHA-256 mismatch"
print("All three runners produced byte-identical final PDFs.")
