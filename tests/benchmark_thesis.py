"""Deterministic synthetic thesis benchmark; no private research data.

A fixed number of body pages is forced for comparable workloads. Each page
contains unique labels and Japanese/English prose, an equation, a citation,
and selected SVG/table content. Timing measures fresh CLI process wall time,
including PDF export, excluding environment setup, generation and PDF parsing.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import platform
from pathlib import Path
import statistics
import subprocess
import sys
import time

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import project

WORK = ROOT / "build" / "performance"

def generate(size: int) -> Path:
    folder = WORK / str(size)
    folder.mkdir(parents=True, exist_ok=True)
    source = folder / "main.typ"
    bib = folder / "references.bib"
    records = []
    body = [
        '#import "/src/template/style.typ": thesis-style, main-matter',
        '#show: thesis-style.with((title: [Synthetic thesis benchmark], author: "Fixture"))',
        '#outline(title: [目次], depth: 2)',
        '#main-matter[',
    ]
    for n in range(1, size + 1):
        chapter, local = divmod(n - 1, 10)
        if local == 0:
            body.append(f"= 合成章 {chapter+1} <chapter-{chapter+1}>")
        else:
            body.append("#pagebreak()")
        body.extend([
            f"== 試験節 {n} <section-{n}>",
            f"BENCHMARKPAGE{n:04d}：本節は組版の性能試験用であり，実際の測定結果ではない．",
            "気相分子の分光実験を想定し，波長，偏光，時間遅延などの条件を記述する．"
            "光電場と物質の相互作用を扱う場合には，モデルの近似とその適用範囲を明確にする．",
            "この文章は和文と欧文の混在，句読点，改行，参照，数式などの組版処理を検証する．"
            "The optical response is represented by a synthetic model for testing only.",
            f"$ E(t) = E_0 exp(-t^2 / tau^2) cos(omega t + phi) $ <eq-{n}>",
            f"本節の式 @eq-{n} を参照する．前の章を含む参照：@eq-1．引用：@fixture{n:04d}．",
        ])
        if n % 5 == 0:
            body.append(f'#figure(image("/src/guide/assets/optics-demo.svg", width: 60%), caption: [模式図 {n}]) <fig-{n}>')
            body.append(f"図の参照：@fig-{n}．")
        if n % 5 == 2:
            body.append(f'#figure(table(columns: 2, [量], [値], [試験番号], [{n}]), caption: [合成表 {n}]) <tab-{n}>')
            body.append(f"表の参照：@tab-{n}．")
        records.append(
            f"@article{{fixture{n:04d}, author={{Test, Author}}, title={{Synthetic Reference {n:04d}}}, "
            f"journaltitle={{Fixture Journal}}, date={{2024}}, volume={{1}}, pages={{{n}--{n+1}}}}}"
        )
    body.extend(['#pagebreak(weak: true)', '#bibliography("references.bib", style: "/src/template/thesis-numeric.csl", title: [参考文献])', ']'])
    source.write_text("\n\n".join(body) + "\n", encoding="utf-8")
    bib.write_text("\n".join(records) + "\n", encoding="utf-8")
    return source

def measure(size: int, repetitions: int):
    source = generate(size)
    output = source.with_suffix(".pdf")
    command = [str(project.BIN), "compile", "--root", str(ROOT), "--ignore-system-fonts",
               "--font-path", str(project.FONTS), str(source), str(output)]
    durations, hashes = [], []
    for _ in range(repetitions):
        start = time.perf_counter()
        result = subprocess.run(command, cwd=ROOT, capture_output=True, timeout=120)
        durations.append(time.perf_counter() - start)
        result.check_returncode()
        if b"warning:" in result.stderr.lower():
            raise RuntimeError(result.stderr.decode("utf-8", errors="replace"))
        hashes.append(hashlib.sha256(output.read_bytes()).hexdigest())
    assert len(set(hashes)) == 1, "Repeated benchmark output differs"
    doc = PdfReader(output)
    marker_pages = {}
    for index, page in enumerate(doc.pages):
        text = page.extract_text()
        import re
        for match in re.finditer(r"BENCHMARKPAGE(\d{4})", text):
            marker = int(match.group(1))
            assert marker not in marker_pages, f"Duplicate body marker {marker}"
            marker_pages[marker] = index
    assert sorted(marker_pages) == list(range(1, size+1)), "Missing body pages"
    assert len(set(marker_pages.values())) == size, "Body markers share a physical page"
    assert [marker_pages[n] for n in range(1, size+1)] == list(range(marker_pages[1], marker_pages[1]+size)), "Unexpected overflow or blank page in body"
    data = {
        "body_pages": size, "total_pdf_pages": len(doc.pages),
        "sections": size, "citations": size, "figures": size//5,
        "equations": size, "tables": len([n for n in range(1,size+1) if n%5==2]),
        "seconds": durations, "median_seconds": statistics.median(durations),
        "pdf_bytes": output.stat().st_size, "pdf_sha256": hashes[0],
    }
    print("BENCHMARK_RESULT=" + json.dumps(data, sort_keys=True), flush=True)
    return data

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sizes", type=int, nargs="+", default=[100, 200, 300])
    parser.add_argument("--repetitions", type=int, default=3)
    args = parser.parse_args()
    if min(args.sizes) < 10 or max(args.sizes) > 300 or args.repetitions < 1:
        parser.error("sizes must be 10–300 and repetitions positive")
    project.check()
    results = [measure(size, args.repetitions) for size in args.sizes]
    report = {"platform": platform.platform(), "machine": platform.machine(),
              "typst": project.VERSION, "results": results}
    (WORK / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True)+"\n", encoding="utf-8")

if __name__ == "__main__":
    main()
