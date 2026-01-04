# compare.py
# --------------------------------------------
# Regulatory Impact & Gap Analyzer – UI
# --------------------------------------------

import streamlit as st
import backend




def run():
    st.header("📑 Regulatory Impact Analyzer")
    # st.set_page_config(
    #     page_title="Regulatory Impact & Gap Analyzer",
    #     layout="wide"
    # )

    st.title("📑 Regulatory Impact & Gap Analyzer")
    st.caption("Decision-support tool aligned with 21 CFR Part 11")

    # ------------------------------------------------
    # Inputs
    # ------------------------------------------------
    st.markdown("## 1️⃣ Upload Updated Regulatory Document")
    reg_pdf = st.file_uploader("Regulatory PDF", type=["pdf"])

    st.markdown("## 2️⃣ Upload Internal Documents")
    internal_pdfs = st.file_uploader(
        "Internal PDFs",
        type=["pdf"],
        accept_multiple_files=True
    )

    selected_requirement = None

    # ------------------------------------------------
    # Regulatory Requirement Selection
    # ------------------------------------------------
    if reg_pdf:
        reg_blocks = backend.extract_pdf_blocks(reg_pdf)
        reg_sections = backend.merge_blocks(reg_blocks)
        candidates = backend.extract_candidate_requirements(reg_sections)

        st.markdown("## 3️⃣ Select Key Regulatory Requirement")
        if candidates:
            selected_requirement = st.selectbox(
                "Select requirement",
                candidates
            )
        else:
            st.warning("No clear regulatory requirements detected.")

    # ------------------------------------------------
    # Run Analysis
    # ------------------------------------------------
    if st.button("🔍 Run Impact Analysis"):
        if not reg_pdf or not internal_pdfs or not selected_requirement:
            st.error("Please upload documents and select a requirement.")
            st.stop()

        st.success("Running analysis...")

        audit_log = []

        for pdf in internal_pdfs:
            blocks = backend.extract_pdf_blocks(pdf)
            sections = backend.merge_blocks(blocks)

            corpus = [s["text"] for s in sections]
            matches = backend.semantic_match(selected_requirement, corpus)

            matched_texts = [sections[i]["text"] for i, _ in matches]

            verdict, gaps = backend.evaluate_compliance(
                selected_requirement,
                matched_texts
            )

            llm_insight = backend.llm_decision_placeholder(
                selected_requirement,
                {"sections": matched_texts}
            )

            audit_log.append(
                backend.audit_entry(pdf.name, verdict)
            )

            icon = "🟢" if verdict == "COMPLIANT" else "🔴"

            with st.expander(f"{icon} {pdf.name} — {verdict}"):
                if verdict == "COMPLIANT":
                    st.success("All quantitative criteria satisfied.")
                else:
                    st.error("Regulatory gaps detected.")
                    for g in gaps:
                        st.write("•", g)

                st.markdown("**AI Decision Support (Optional):**")
                st.info(llm_insight["explanation"])

        # ------------------------------------------------
        # Audit Log
        # ------------------------------------------------
        st.markdown("## 🧾 21 CFR Part 11 – Audit Log")
        st.code("\n".join(audit_log), language="text")
