import os
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import HumanMessage
from langchain_core.runnables import RunnablePassthrough
from langchain_openai import ChatOpenAI,OpenAIEmbeddings
from langchain_pinecone import PineconeVectorStore
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_pinecone import PineconeVectorStore
from langchain_ollama import ChatOllama
from langsmith import traceable
from langchain_core.output_parsers import StrOutputParser
from operator import itemgetter


load_dotenv()
print("Initializing Components...")
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
llm=ChatOllama(
    model="qwen3:1.7b",
    temperature=0.1
)

vectorstore=PineconeVectorStore(
    index_name=os.environ["INDEX_NAME"],embedding=embeddings
)
retriever=vectorstore.as_retriever(search_kwargs={"k":3})

prompt_template=ChatPromptTemplate.from_template(
    """Answer the question based on only the following context:
    {context}
    Question:{question}
    provid a detiled answer:"""
)

def format_docs(docs):
    """Format retrieved documents into a single string."""
    return "\n\n".join(doc.page_content for doc in docs)

#LCEL.#langchain expression language
@traceable(name="RAG Pipeline")
def retrieval_chain_with_lcel(query:str):
    """
    Simple retrieval chain without LCEL.
    Manually retrives documents,foramts them and generates a response

    Limitations:
    -Manual step by step execution
    -No build-in streaming support
    -No async support without additional code
    -Harder to compose with other chains
    -More verbose and error-prone
    """
    retrieval_chain=(
        RunnablePassthrough.assign(
            context = itemgetter("question") | retriever | format_docs
        )
        | prompt_template
        | llm
        | StrOutputParser()
        )
    return retrieval_chain.invoke({"question":query})


if __name__=='__main__':
    print("Retreiving..")
    query="what is Pinecone in machine learning"
    # result_raw=llm.invoke([HumanMessage(content=query)])
    # print(result_raw.content)
    result_with_lcel=retrieval_chain_with_lcel(query)
    print(result_with_lcel)