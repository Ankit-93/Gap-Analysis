# backend.py
# --------------------------------------------
# Regulatory Impact & Gap Analyzer – Backend
# --------------------------------------------

import fitz  # PyMuPDF
import hashlib
import re
from datetime import datetime
from typing import List, Dict
from sentence_transformers import SentenceTransformer, util

# ------------------------------------------------
# Load model once (shared, deterministic)
# ------------------------------------------------
MODEL = SentenceTransformer("all-MiniLM-L6-v2")

# ------------------------------------------------
# Utilities
# ------------------------------------------------
def sha_anchor(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def extract_pdf_blocks(uploaded_pdf) -> List[Dict]:
    uploaded_pdf.seek(0)
    doc = fitz.open(stream=uploaded_pdf.read(), filetype="pdf")

    blocks = []
    for page_no, page in enumerate(doc, start=1):
        text = page.get_text("text")
        for para in text.split("\n\n"):
            para = para.strip()
            if len(para) > 40:
                blocks.append({
                    "page": page_no,
                    "text": para
                })
    return blocks


def merge_blocks(blocks: List[Dict], max_len=900) -> List[Dict]:
    merged, buffer, pages = [], "", set()

    for blk in blocks:
        if len(buffer) + len(blk["text"]) <= max_len:
            buffer += " " + blk["text"]
            pages.add(blk["page"])
        else:
            merged.append({
                "text": buffer.strip(),
                "pages": sorted(pages),
                "anchor": sha_anchor(buffer)
            })
            buffer, pages = blk["text"], {blk["page"]}

    if buffer:
        merged.append({
            "text": buffer.strip(),
            "pages": sorted(pages),
            "anchor": sha_anchor(buffer)
        })

    return merged


# ------------------------------------------------
# Regulatory Requirement Handling
# ------------------------------------------------
def extract_candidate_requirements(sections: List[Dict]) -> List[str]:
    keywords = ["shall", "must", "required", "requirement", "should"]
    return [
        s["text"]
        for s in sections
        if any(k in s["text"].lower() for k in keywords)
        and len(s["text"]) < 600
    ]


def semantic_match(requirement: str, corpus: List[str], threshold=0.55):
    q_emb = MODEL.encode(requirement, convert_to_tensor=True)
    c_emb = MODEL.encode(corpus, convert_to_tensor=True)
    scores = util.cos_sim(q_emb, c_emb)[0]

    return [(i, float(s)) for i, s in enumerate(scores) if s >= threshold]


# ------------------------------------------------
# Numeric Compliance Logic (Deterministic)
# ------------------------------------------------
def extract_percentages(text: str) -> List[float]:
    return [float(x) for x in re.findall(r"(\d+(?:\.\d+)?)\s*%", text)]


def evaluate_compliance(requirement: str, section_texts: List[str]):
    """
    Deterministic document-level verdict
    """
    req_percents = extract_percentages(requirement.lower())
    gaps = []
    satisfied = False

    for txt in section_texts:
        values = extract_percentages(txt.lower())
        if not values:
            continue

        checks = []
        for req in req_percents:
            checks.append(any(v >= req for v in values))

        if all(checks):
            satisfied = True
            break

    if satisfied:
        return "COMPLIANT", []

    if req_percents:
        gaps.append("Quantitative thresholds not explicitly met")

    return "NOT COMPLIANT", gaps


# ------------------------------------------------
# LLM DECISION PLACEHOLDER (SAFE)
# ------------------------------------------------
def llm_decision_placeholder(requirement: str, evidence: Dict) -> Dict:
    """
    Placeholder for LLM-based decision support.
    MUST NOT make final compliance decisions.
    """

    return {
        "llm_used": False,
        "recommendation": "REVIEW REQUIRED",
        "confidence": None,
        "explanation": (
            "LLM decision support is currently disabled. "
            "Deterministic rule-based evaluation was applied."
        )
    }


# ------------------------------------------------
# Audit Log Entry
# ------------------------------------------------
def audit_entry(document: str, verdict: str) -> str:
    return f"{datetime.utcnow().isoformat()} | {document} | {verdict}"
