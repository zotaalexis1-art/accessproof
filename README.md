# AccessProof

[![Verification](https://github.com/zotaalexis1-art/accessproof/actions/workflows/ci.yml/badge.svg)](https://github.com/zotaalexis1-art/accessproof/actions/workflows/ci.yml)

**Check whether an accessibility transformation preserved the facts.**

A deterministic, local-first verifier for structured educational and scientific document transformations. An accessible-looking output can silently change a measurement, drop a paragraph, swap reading order, or misrepresent a formula. AccessProof checks those specific failure modes against a trusted source manifest.

## Try it

Python 3.10+; no runtime dependencies, API keys, or network requests. Clone the project first:

```sh
git clone https://github.com/zotaalexis1-art/accessproof.git
cd accessproof
```

```sh
python -m accessproof verify examples/source.json examples/clean.html
python -m accessproof verify examples/source.json examples/corrupted.html
python -m accessproof benchmark
python -m accessproof generate generated-corpus
python -m unittest discover -s tests -v
```

Optional installation: `python -m pip install .`. The CLI exits 0 on pass, 1 on detected verification failure, and 2 on invalid input.

## Interactive local lab and PDF text draft

Run `python -m accessproof demo` and open http://127.0.0.1:8765 in your browser. The lab uses the same Python engine and never renders untrusted HTML.

For PDF text extraction, install the optional dependency with `python -m pip install '.[pdf]'`, then run `python -m accessproof extract-pdf document.pdf draft.json`. This produces a **draft**, not a verified manifest. Review and correct it independently before changing source_status to reviewed. Tagged structure, charts, formulas and OCR are not provided by this adapter.

## What it verifies

| Source element | Assertions |
| --- | --- |
| Heading | Native heading level, exact normalized text |
| Paragraph | Native paragraph, exact normalized text |
| Formula verbalization | Visible text, math role, accessible label |
| Chart data table | Caption, scoped headers, units, row order, exact decimal values |
| Document | Unique IDs, missing/extra blocks, annotated DOM order |

Source manifests and HTML annotations form a deliberately narrow interchange contract; see [format](docs/format.md). A pass is not PDF/UA, WCAG, or screen-reader certification. Mathematical equivalence, source PDF extraction, arbitrary HTML, CSS visibility, image descriptions, hidden/unannotated content, and assistive technology behavior are outside the current verification guarantee.

## Reproducible preliminary benchmark

120 deterministic synthetic pairs: 10 clean controls and 110 corrupted inputs across 11 mutation categories. The checked-in [result](docs/benchmark-results.json) reports 110 true positives, 10 true negatives, 0 false positives, and 0 false negatives on these cases. This is an internal regression corpus designed around supported rules, not evidence of generalization, a comparison with other tools, or independent validation.

## Evaluate a separately labeled corpus

Run `python -m accessproof evaluate examples/evaluation.json` for a two-case smoke test. The evaluation runner accepts a local manifest of independently labeled source/output pairs, records SHA-256 hashes, and reports accuracy, precision, recall and per-category results. The included example is synthetic and is not independent research evidence. See [evaluation protocol](docs/evaluation.md).

## Roadmap

- Collect independent, licensed accessibility transformation pairs and separate held-out evaluation.
- Add adapters for tagged PDFs and MathML, and test against independent ground truth.
- Evaluate reading-order and chart fidelity with accessibility specialists and assistive technology users.
- Publish baseline comparisons, error analysis, and negative results.

See the [manifest JSON Schema](schema/source-v1.schema.json), [milestones](docs/roadmap.md), [evaluation protocol](docs/evaluation.md), [contributing](CONTRIBUTING.md), and [security](SECURITY.md). MIT licensed. Experimental development version; initial pre-release v0.1.0.
