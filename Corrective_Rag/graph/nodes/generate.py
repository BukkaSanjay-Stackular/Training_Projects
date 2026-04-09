from typing import Any, Dict
from graph.chains.generation import generation_chain
from graph.state import GraphState

def _format_docs_with_sources(documents) -> tuple[str, list[dict]]:
    sources: list[dict] = []
    parts: list[str] = []
    for i, d in enumerate(documents or []):
        md = dict(getattr(d, "metadata", {}) or {})
        source = md.get("source") or md.get("url") or md.get("link") or "unknown"
        title = md.get("title") or md.get("page_title") or ""
        sources.append({"source": source, "title": title})
        parts.append(f"[{i+1}] Source: {source}\n{d.page_content}")
    return "\n\n".join(parts), sources

def generate(state: GraphState) -> Dict[str,Any]:
    print("---GENERATE---")
    question=state["question"]
    documents=state["documents"]

    context, sources = _format_docs_with_sources(documents)
    chat_history = state.get("chat_history", [])
    chat_history_text = "\n".join([f"User: {u}\nAssistant: {a}" for (u, a) in chat_history])

    generation=generation_chain.invoke(
        {"context": context, "question": question, "chat_history": chat_history_text}
    )
    return {
        "documents": documents,
        "question": question,
        "generation": generation,
        "sources": sources,
    }