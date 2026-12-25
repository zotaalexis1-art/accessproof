"""Opt-in PDF text extraction; never treats automatic extraction as verified truth."""
from pathlib import Path

def extract_pdf(path: Path):
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise ValueError("PDF adapter requires optional pypdf: install with pip install '.[pdf]'") from exc
    try:
        reader = PdfReader(str(path), strict=False)
        if reader.is_encrypted:
            raise ValueError("Encrypted PDFs are not supported.")
        blocks, warnings = [], []
        for i,page in enumerate(reader.pages,1):
            text = page.extract_text() or ""
            if not text.strip():
                warnings.append(f"Page {i}: no extractable text; OCR/manual transcription required.")
                continue
            blocks.append({"id":f"page-{i:04}","kind":"text","text":text.strip()})
        if not blocks:
            raise ValueError("No extractable PDF text; use independently reviewed transcription.")
        return {"schema_version":1,"document_id":path.stem,"source_status":"draft",
                "extraction":{"method":"pypdf text extraction","pages":len(reader.pages),"warnings":warnings,
                 "coverage":"Text only, one block per nonempty page. Does not extract tagged structure, tables, formulas, images, or reliable reading order."},
                "blocks":blocks}
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError(f"PDF extraction failed: {type(exc).__name__}") from exc
