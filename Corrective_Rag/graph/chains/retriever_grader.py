from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel,Field
from langchain_google_genai import ChatGoogleGenerativeAI

llm=ChatGoogleGenerativeAI(model="gemini-2.5-flash",temperature=0)

class GradeDocuments(BaseModel):
    """Binary score for relevance check on retrived documents."""
    binary_score: str=Field(
        description="Documents are relevant to the question ,'yes' or 'no'"
    )

structured_llm_grader=llm.with_structured_output(GradeDocuments)

system="""You are a grader assessing relevance of a retrieved documents to a user question.\n 
        If the document contains keyword(s) or semantic meaning releated to the question , grade it as relevance.\n
        give a binary score 'yes' or 'no' score to indicate whether the document is relevant to the question."""



grade_prompt=ChatPromptTemplate.from_messages(
    [
        ("system",system),
        ("human","Retrived document: \n\n {document} \n\n User question: {question}"),
    ]
)


retriever_grader=grade_prompt | structured_llm_grader 