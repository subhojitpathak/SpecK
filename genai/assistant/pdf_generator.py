"""Team Standard: Deterministic minimal PDF generator for unit tests.

This writes a small, valid PDF file directly without external dependencies.
It constructs a minimal PDF with a header and a single page containing text
derived from the assistant output JSON.
"""
import json
import os
from typing import Any


def _escape_pdf_text(text: str) -> str:
    # minimal escaping for parentheses
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def generate_pdf_from_assistant_output(input_json_path: str, output_pdf_path: str) -> None:
    # read structured assistant output
    with open(input_json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    title = data.get("title", "Assistant Report")
    lines = [title]
    for ex in data.get("examples", []):
        q = ex.get("query", "")
        p = ex.get("prediction", "")
        lines.append(f"Q: {q}")
        lines.append(f"A: {p}")
    # Create a very small PDF file. This is not a full-featured PDF but is
    # valid enough for CI checks: starts with %PDF and contains text objects.
    # Build PDF objects manually.
    content_stream = "\n".join([f"({ _escape_pdf_text(l) }) Tj" for l in lines])
    # wrap content in a text object
    content = "BT /F1 12 Tf 50 750 Td " + content_stream + " ET"
    # build minimal xref and objects
    objs = []
    # %%PDF header
    # 1: Catalog
    objs.append(b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n")
    # 2: Pages
    objs.append(b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n")
    # 3: Page
    objs.append(b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>\nendobj\n")
    # 4: Contents stream
    content_bytes = content.encode("utf-8")
    objs.append(b"4 0 obj\n<< /Length %d >>\nstream\n" % len(content_bytes) + content_bytes + b"\nendstream\nendobj\n")
    # 5: Font
    objs.append(b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n")
    # assemble file
    with open(output_pdf_path, "wb") as f:
        f.write(b"%PDF-1.4\n")
        offsets = []
        for o in objs:
            offsets.append(f.tell())
            f.write(o)
        xref_pos = f.tell()
        # write xref
        f.write(b"xref\n0 %d\n" % (len(objs) + 1))
        f.write(b"0000000000 65535 f \n")
        for off in offsets:
            f.write(b"%010d 00000 n \n" % off)
        # trailer
        f.write(b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, xref_pos))

    # basic validation: ensure file created and not empty
    if not os.path.exists(output_pdf_path) or os.path.getsize(output_pdf_path) == 0:
        raise IOError("Failed to write PDF file")
