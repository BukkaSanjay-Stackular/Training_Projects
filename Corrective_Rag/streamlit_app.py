from __future__ import annotations

import os
from typing import List, Tuple

import streamlit as st
from dotenv import load_dotenv

from graph.graph import app
from ingestion import (
    PineconeConfig,
    load_company_website,
    load_local_text_files,
    load_pdfs,
    split_documents,
    upsert_documents,
)

_ENV_PATH = os.path.join(os.path.dirname(__file__), ".env")
load_dotenv(dotenv_path=_ENV_PATH, override=True)


st.set_page_config(page_title="Stackular Chatbot (RAG)", page_icon="💬", layout="wide")

st.title("Stackular Chatbot (RAG)")
st.caption("Streamlit MVP: Pinecone RAG + optional web search fallback + sources.")


def _init_state() -> None:
    if "messages" not in st.session_state:
        st.session_state.messages: List[dict] = []


def _chat_history_pairs(messages: List[dict]) -> List[Tuple[str, str]]:
    pairs: List[Tuple[str, str]] = []
    last_user: str | None = None
    for m in messages:
        if m["role"] == "user":
            last_user = m["content"]
        elif m["role"] == "assistant" and last_user is not None:
            pairs.append((last_user, m["content"]))
            last_user = None
    return pairs[-6:]


_init_state()


with st.sidebar:
    st.subheader("Index / ingestion")

    try:
        cfg = PineconeConfig.from_env()
        st.success(f"Using Pinecone index: `{cfg.index_name}` (ns: `{cfg.namespace}`)")
    except Exception as e:
        st.error(str(e))
        st.stop()

    render_js = st.checkbox("Render JS pages (Playwright)", value=True)
    website_only = st.checkbox("Ingest company website", value=True)

    pdf_dir = st.text_input("PDF folder (optional)", value="")
    internal_dir = st.text_input("Internal docs folder (optional)", value="")

    if st.button("Run ingestion (upsert to Pinecone)"):
        with st.spinner("Loading documents..."):
            docs = []
            if website_only:
                docs.extend(load_company_website(render_js=render_js))

            if pdf_dir.strip() and os.path.isdir(pdf_dir):
                pdf_paths = [
                    os.path.join(pdf_dir, f)
                    for f in os.listdir(pdf_dir)
                    if f.lower().endswith(".pdf")
                ]
                docs.extend(load_pdfs(pdf_paths))

            if internal_dir.strip() and os.path.isdir(internal_dir):
                text_paths = []
                for root, _, files in os.walk(internal_dir):
                    for f in files:
                        if f.lower().endswith((".txt", ".md")):
                            text_paths.append(os.path.join(root, f))
                docs.extend(load_local_text_files(text_paths))

        with st.spinner("Chunking..."):
            chunks = split_documents(docs)

        with st.spinner("Upserting to Pinecone..."):
            n = upsert_documents(chunks)

        st.success(f"Upserted {n} chunks.")

    st.divider()
    if st.button("Clear chat"):
        st.session_state.messages = []


for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
        if m["role"] == "assistant" and m.get("sources"):
            with st.expander("Sources"):
                for i, s in enumerate(m["sources"], start=1):
                    title = s.get("title") or ""
                    src = s.get("source") or "unknown"
                    st.markdown(f"{i}. {title} `{src}`")


prompt = st.chat_input("Ask about Stackular (services, portfolio, careers, contact, etc.)")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            chat_history = _chat_history_pairs(st.session_state.messages)
            result = app.invoke({"question": prompt, "chat_history": chat_history})
            answer = result.get("generation", "")
            sources = result.get("sources", [])

        st.markdown(answer)
        if sources:
            with st.expander("Sources"):
                for i, s in enumerate(sources, start=1):
                    title = s.get("title") or ""
                    src = s.get("source") or "unknown"
                    st.markdown(f"{i}. {title} `{src}`")

    st.session_state.messages.append(
        {"role": "assistant", "content": answer, "sources": sources}
    )

