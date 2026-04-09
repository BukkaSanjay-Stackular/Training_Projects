from typing import List, TypedDict, NotRequired, Tuple

from langchain_core.documents import Document

class GraphState(TypedDict):
    """
    Represents the sate of our Graph.

    Attributes:
        question: question
        generation: LLM generation
        web_search: whether to add search
        documents: list of documents
    """

    question: str
    generation: str
    web_search: bool
    documents: List[Document]
    sources: NotRequired[List[dict]]
    chat_history: NotRequired[List[Tuple[str, str]]]

    