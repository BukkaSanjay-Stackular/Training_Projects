from typing import Any, Dict
from graph.state import GraphState
from ingestion import get_retriever

_retriever = None


def _get_cached_retriever():
    global _retriever
    if _retriever is None:
        _retriever = get_retriever(k=6)
    return _retriever


def retrieve(state: GraphState)->Dict[str,Any]:
    print("--RETRIEVE--")
    question=state["question"]
    documents=_get_cached_retriever().invoke(question)
    return {"documents":documents,"question":question}