from typing import Any, Dict
from langchain_core.documents import Document
from langchain_tavily import TavilySearch
from graph.state import GraphState
from dotenv import load_dotenv

load_dotenv()

web_search_tool = TavilySearch(max_results=10)

def web_search(state: GraphState) -> Dict[str, Any]:

    print("---WEB SEARCH---")

    question = state["question"]
    documents = state["documents"]

    tavily_results = web_search_tool.invoke({"query": question})

    # Handle both response formats
    if isinstance(tavily_results, list):
        joined_tavily_result = "\n".join(
            [r["content"] for r in tavily_results]
        )
    else:
        joined_tavily_result = str(tavily_results)

    web_results = Document(
        page_content=joined_tavily_result,
        metadata={"source": "tavily", "query": question},
    )

    if documents is not None:
        documents.append(web_results)
    else:
        documents = [web_results]

    return {
        "documents": documents,
        "question": question
    }


if __name__ == "__main__":
    web_search(state={"question": "agent memory", "documents": None})