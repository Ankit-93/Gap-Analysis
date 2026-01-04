import streamlit as st
from apps import regulatory, compare

st.sidebar.title("Navigation")
# st.set_page_config(
#     page_title="Regulatory Intelligence Platform",
#     layout="wide"
# )
page = st.sidebar.radio(
    "Select Application",
    ["Regulatory Impact Analyzer", "PDF Change Comparator"]
)

if page == "Regulatory Impact Analyzer":
    regulatory.run()
elif page == "PDF Change Comparator":
    compare.run()

#streamlit run app.py --server.fileWatcherType none
