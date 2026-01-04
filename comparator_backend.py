# comparator_backend.py
# --------------------------------------------------
# PDF Comparator Backend (Deterministic & Audit-safe)
# --------------------------------------------------

import fitz  # PyMuPDF
from datetime import datetime
from typing import List, Dict

# --------------------------------------------------
# PDF Extraction
# --------------------------------------------------
def extract_pdf_blocks(pdf_file) -> List[Dict]:
    pdf_file.seek(0)
    doc = fitz.open(stream=pdf_file.read(), filetype="pdf")

    blocks = []
    for page_no, page in enumerate(doc, start=1):
        text = page.get_text("text")
        paras = [p.strip() for p in text.split("\n\n") if len(p.strip()) > 40]

        for idx, para in enumerate(paras):
            blocks.append({
                "page": page_no,
                "block_id": f"{page_no}_{idx}",
                "text": para
            })
    return blocks


# --------------------------------------------------
# Diff Engine
# --------------------------------------------------
def diff_blocks(old_blocks, new_blocks) -> List[Dict]:
    old_map = {b["block_id"]: b for b in old_blocks}
    new_map = {b["block_id"]: b for b in new_blocks}

    results = []
    all_ids = set(old_map) | set(new_map)

    for bid in sorted(all_ids):
        old = old_map.get(bid)
        new = new_map.get(bid)

        if old and new:
            if old["text"] != new["text"]:
                results.append({
                    "type": "MODIFIED",
                    "page": new["page"],
                    "old": old["text"],
                    "new": new["text"]
                })
        elif new and not old:
            results.append({
                "type": "ADDED",
                "page": new["page"],
                "new": new["text"]
            })
        elif old and not new:
            results.append({
                "type": "REMOVED",
                "page": old["page"],
                "old": old["text"]
            })

    return results


# --------------------------------------------------
# Impact Classification (Explainable)
# --------------------------------------------------
def classify_impact(text: str) -> str:
    high_risk_terms = [
        "shall", "must", "required", "effectiveness",
        "validation", "compliance", "acceptance"
    ]
    if any(t in text.lower() for t in high_risk_terms):
        return "🔴 High (Potential Regulatory Impact)"
    return "🟢 Low (Editorial)"


# --------------------------------------------------
# Highlighting Logic
# --------------------------------------------------
def highlight_and_render_page(pdf_file, page_no: int, highlight_text: str) -> bytes:
    """
    Highlights text on a page and returns PNG bytes.
    """
    pdf_file.seek(0)
    doc = fitz.open(stream=pdf_file.read(), filetype="pdf")
    page = doc[page_no - 1]

    # Find & highlight matching text
    for rect in page.search_for(highlight_text[:200]):
        page.add_highlight_annot(rect)

    # Render page
    mat = fitz.Matrix(2, 2)
    pix = page.get_pixmap(matrix=mat)
    return pix.tobytes("png")


# --------------------------------------------------
# Audit Log
# --------------------------------------------------
def generate_audit_log(diffs: List[Dict]) -> List[str]:
    return [
        f"{datetime.utcnow().isoformat()} | {d['type']} | Page {d['page']}"
        for d in diffs
    ]
