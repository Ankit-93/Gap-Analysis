# Create sample regulatory and internal PDF files for testing

from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

styles = getSampleStyleSheet()

def make_pdf(path, paragraphs):
    doc = SimpleDocTemplate(path)
    story = [Paragraph(p, styles["Normal"]) for p in paragraphs]
    doc.build(story)

# Regulatory PDF
reg_paras = [
    "Section 6.1 System Effectiveness",
    "The system shall demonstrate at least 90% effectiveness when evaluated under simulated use conditions.",
    "The false acceptance rate must not exceed 2.5% across all primary use cases.",
    "This requirement applies to all primary device functions."
]

make_pdf("regulatory_sample.pdf", reg_paras)

# Internal PDF 1 (partial compliance)
int1_paras = [
    "Design Verification Summary",
    "The system effectiveness was evaluated during verification testing.",
    "Results indicate effectiveness above acceptable limits.",
    "False acceptance criteria are discussed qualitatively."
]

make_pdf("internal_doc_1.pdf", int1_paras)

# Internal PDF 2 (compliant)
int2_paras = [
    "Verification Test Report",
    "The system demonstrated 92% effectiveness under simulated use.",
    "Measured false acceptance rate was 2.1%, meeting acceptance criteria.",
    "All primary functions were included in the test scope."
]

make_pdf("internal_doc_2.pdf", int2_paras)

("regulatory_sample.pdf", "internal_doc_1.pdf", "internal_doc_2.pdf")
