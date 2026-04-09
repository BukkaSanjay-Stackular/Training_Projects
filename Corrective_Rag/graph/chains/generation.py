from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0
)

prompt = ChatPromptTemplate.from_template("""
You are a helpful support chatbot assistant for Stackular Company.

Use the following context to answer the question.
- If the answer is not in the context, say you don't know and suggest the best next step (e.g., contact page).
- Prefer short, precise answers.
- When possible, include relevant source URLs from the context.

Conversation so far (may be empty):
{chat_history}

Context:
{context}

Question:
{question}

Answer:
""")

generation_chain = prompt | llm | StrOutputParser()