from typing import Any, Dict

from graph.chains.retriever_grader import retriever_grader
from graph.state import GraphState

def grade_documents(state: GraphState) -> Dict[str, Any]:
    """
    Determines whether the retrived documents are relevant to the question 
    If any document is not relevant , we will set a flag to run web search

    Args:
        state (dict): The current graph state
    
        
    Returns:
        state(dict): Filtered out irrelevant documents and updated web_search state
    """
    print("---Checking document relevance to question---")

    question=state["question"]
    documents=state["documents"]

    filtered_docs=[]
    web_search=False
    for d in documents:
        score = retriever_grader.invoke(
            {"question": question,"document":d.page_content}
        )
        grade=score.binary_score
        if grade.lower()=="yes":
            print("---GRADE: DOCUMENT RELEVANT---")
            filtered_docs.append(d)

        else:
            print("---GRADE:DOCUMENT NOT RELEVANT---")
            continue

    # Only trigger web search if we found no relevant internal chunks.
    if len(filtered_docs) == 0:
        web_search = True

    return {"documents": filtered_docs, "question": question, "web_search": web_search}

