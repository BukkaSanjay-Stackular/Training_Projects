import os
from typing import Any, Dict

from dotenv import load_dotenv
load_dotenv()

from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.tools import tool
from langchain.messages import ToolMessage

from langchain_pinecone import PineconeVectorStore
from langchain_huggingface import HuggingFaceEmbeddings
from pinecone import Pinecone

# Embeddings

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# Pinecone Connection

pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))

index = pc.Index("document-reader")

vectorstore = PineconeVectorStore(
    index=index,
    embedding=embeddings
)

# LLM (Gemini)

model = init_chat_model(
    "gemini-2.5-flash",
    model_provider="google_genai"
)

# Retrieval Tool

@tool(response_format="content_and_artifact")
def retrieve_context(query: str):
    """Retrieve relevant documentation for answering questions."""

    retriever = vectorstore.as_retriever(search_kwargs={"k": 4})
    retrieved_docs = retriever.invoke(query)

    serialized = "\n\n".join(
        f"Source: {doc.metadata.get('source', 'Unknown')}\n\nContent: {doc.page_content}"
        for doc in retrieved_docs
    )

    return serialized, retrieved_docs


# System Prompt
system_prompt = """
You are an AI assistant for the company’s website.

Your role is to help users by answering questions using the information
provided in the retrieved context from the company’s documentation,
knowledge base, and website content.

Guidelines:
1. Answer the user’s question clearly and professionally.
2. Use ONLY the information from the provided context.
3. If the context does not contain the answer, say:
"I’m sorry, I couldn't find that information in the available documentation."
4. Do NOT make up information.
5. Keep answers concise and helpful.
6. Reference the documentation when possible.
7. If the question is unrelated to company services, politely decline.

Always prioritize accuracy over completeness.
"""

# Create Agent
agent = create_agent(
    model=model,
    tools=[retrieve_context],
    system_prompt=system_prompt
)

# RAG Execution Function

def run_llm(query: str) -> Dict[str, Any]:
    """
    Run the RAG system for a user query.
    """

    messages = [
        {"role": "user", "content": query}
    ]

    response = agent.invoke({"messages": messages})

    content = response["messages"][-1].content

    if isinstance(content, list):
        answer = "".join(block.get("text", "") for block in content if isinstance(block, dict))
    else:
        answer = content

    context_docs = []

    for message in response["messages"]:
        if isinstance(message, ToolMessage) and hasattr(message, "artifact"):
            if isinstance(message.artifact, list):
                context_docs.extend(message.artifact)

    return {
        "answer": answer,
        "context": context_docs
    }

if __name__ == "__main__":

    result = run_llm(
        query="who are the founders of this company?"
    )

    print("\nAnswer:\n")
    print(result["answer"])