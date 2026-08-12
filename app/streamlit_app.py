import os

import requests
import streamlit as st


API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

st.set_page_config(page_title="AI Research Paper Assistant", page_icon="RP", layout="wide")
st.title("AI Research Paper Assistant")

with st.sidebar:
    st.header("Paper Library")
    uploaded_files = st.file_uploader(
        "Upload PDF papers",
        type=["pdf"],
        accept_multiple_files=True,
    )
    if st.button("Index papers", type="primary", disabled=not uploaded_files):
        files = [
            ("files", (uploaded_file.name, uploaded_file.getvalue(), "application/pdf"))
            for uploaded_file in uploaded_files or []
        ]
        with st.spinner("Indexing papers..."):
            response = requests.post(f"{API_BASE_URL}/papers/upload", files=files, timeout=180)
        if response.ok:
            st.success(response.json()["message"])
            st.caption(f"Indexed chunks: {response.json().get('indexed_chunks', 0)}")
        else:
            st.error(response.text)

tabs = st.tabs(["Ask", "Summary", "Compare", "Research Gaps"])

with tabs[0]:
    question = st.text_area("Question", placeholder="What are the main limitations?")
    top_k = st.slider("Evidence chunks", min_value=1, max_value=20, value=5)
    if st.button("Ask papers", disabled=not question.strip()):
        with st.spinner("Reading evidence..."):
            response = requests.post(
                f"{API_BASE_URL}/papers/ask",
                json={"question": question, "top_k": top_k},
                timeout=180,
            )
        if response.ok:
            payload = response.json()
            st.markdown(payload["answer"])
            if payload.get("sources"):
                st.subheader("Sources")
                st.dataframe(payload["sources"], use_container_width=True)
        else:
            st.error(response.text)

with tabs[1]:
    summary_k = st.slider("Summary evidence chunks", min_value=1, max_value=30, value=8)
    if st.button("Generate summary"):
        with st.spinner("Summarizing corpus..."):
            response = requests.post(
                f"{API_BASE_URL}/papers/summary",
                json={"top_k": summary_k},
                timeout=180,
            )
        if response.ok:
            payload = response.json()
            st.markdown(payload["answer"])
            st.dataframe(payload.get("sources", []), use_container_width=True)
        else:
            st.error(response.text)

with tabs[2]:
    compare_k = st.slider("Comparison evidence chunks", min_value=1, max_value=30, value=10)
    if st.button("Compare papers"):
        with st.spinner("Comparing papers..."):
            response = requests.post(
                f"{API_BASE_URL}/papers/compare",
                json={"top_k": compare_k},
                timeout=180,
            )
        if response.ok:
            payload = response.json()
            st.markdown(payload["answer"])
            st.dataframe(payload.get("sources", []), use_container_width=True)
        else:
            st.error(response.text)

with tabs[3]:
    gaps_k = st.slider("Gap-analysis evidence chunks", min_value=1, max_value=30, value=12)
    if st.button("Find research gaps"):
        with st.spinner("Looking for gaps..."):
            response = requests.post(
                f"{API_BASE_URL}/papers/gaps",
                json={"top_k": gaps_k},
                timeout=180,
            )
        if response.ok:
            payload = response.json()
            st.markdown(payload["answer"])
            st.dataframe(payload.get("sources", []), use_container_width=True)
        else:
            st.error(response.text)
