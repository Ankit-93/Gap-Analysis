# comparator_app.py
# --------------------------------------------------
# PDF Comparator – Streamlit Frontend
# --------------------------------------------------

import streamlit as st
import comparator_backend as backend

# --------------------------------------------------
# UI
# --------------------------------------------------
def run():
    st.header("📘 PDF Change Comparator")
    st.caption("Visual page-level comparison with highlights")

    old_pdf = st.file_uploader("Upload OLD PDF", type=["pdf"], key="old")
    new_pdf = st.file_uploader("Upload NEW PDF", type=["pdf"], key="new")

    if st.button("🔍 Compare PDFs"):
        if not old_pdf or not new_pdf:
            st.error("Please upload both PDFs.")
            return

        with st.spinner("Extracting and comparing documents..."):
            old_blocks = backend.extract_pdf_blocks(old_pdf)
            new_blocks = backend.extract_pdf_blocks(new_pdf)
            diffs = backend.diff_blocks(old_blocks, new_blocks)

        if not diffs:
            st.success("No changes detected.")
            return

        st.success(f"{len(diffs)} changes detected")

        # --------------------------------------------------
        # Display Results
        # --------------------------------------------------
        for i, d in enumerate(diffs):
            text_for_impact = d.get("new") or d.get("old")
            impact = backend.classify_impact(text_for_impact)

            label = f"{d['type']} | Page {d['page']} | {impact}"

            with st.expander(label):
                if d["type"] == "MODIFIED":
                    st.markdown("**Old Text**")
                    st.write(d["old"])
                    st.markdown("**New Text**")
                    st.write(d["new"])

                elif d["type"] == "ADDED":
                    st.markdown("**Added Text**")
                    st.write(d["new"])

                elif d["type"] == "REMOVED":
                    st.markdown("**Removed Text**")
                    st.write(d["old"])

                if st.button(
                    f"👁 View highlighted page {d['page']}",
                    key=f"view_{i}"
                ):
                    img = backend.highlight_and_render_page(
                        new_pdf if d["type"] != "REMOVED" else old_pdf,
                        d["page"],
                        text_for_impact
                    )
                    st.image(
                        img,
                        caption=f"Page {d['page']} – highlighted",
                        use_column_width=True
                    )

        # --------------------------------------------------
        # Audit Log
        # --------------------------------------------------
        st.markdown("## 🧾 Audit Log (21 CFR Part 11)")
        audit = backend.generate_audit_log(diffs)
        st.code("\n".join(audit), language="text")
