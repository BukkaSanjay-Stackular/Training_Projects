import streamlit as st
import chromadb
from sentence_transformers import SentenceTransformer
from groq import Groq

# Initialize embedding model and database
model = SentenceTransformer("BAAI/bge-small-en")
client = chromadb.PersistentClient(path="./chroma_db")

try:
    collection = client.get_collection(name="stackular")
except:
    st.error("Collection not found. Run ingest.py first.")
    st.stop()

# Initialize Groq client
GROQ_API_KEY = "your_groq_api_key_here"
groq_client = Groq(api_key=GROQ_API_KEY)

# Streamlit UI
st.set_page_config(page_title="Stackular Chatbot")
st.title("Stackular Chatbot")

# Store chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# User input
query = st.chat_input("Ask something...")

if query:
    # Show user message
    st.session_state.messages.append({"role": "user", "content": query})
    with st.chat_message("user"):
        st.write(query)

    # Handle greetings (bypass RAG)
    greetings = ["hi", "hello", "hey", "hii", "good morning", "good evening"]

    if query.lower().strip() in greetings:
        answer = "Hi! How can I help you with Stackular today?"
    else:
        # Embed query (BGE format)
        query_embedding = model.encode(
            "query: " + query
        ).tolist()

        # Retrieve context
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=5
        )

        context = "\n\n".join(results["documents"][0])

        # Friendly + short answer prompt
        prompt = f"""
You are a friendly AI assistant for Stackular.

- Answer in a short, clear, and conversational way (2-3 lines max)
- Be helpful and natural
- If exact answer is not found, give best possible answer from context
- Do NOT say "I don't know" unless nothing is relevant
- If multiple locations are mentioned, list ALL clearly
- Do not assume or guess
- Be short and precise (2-3 lines)
- If conflicting info exists, summarize it properly

Context:
{context}

Question:
{query}

Answer:
"""

        # LLM call
        response = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a friendly and concise assistant."},
                {"role": "user", "content": prompt}
            ]
        )

        answer = response.choices[0].message.content

    # Show assistant response
    st.session_state.messages.append({"role": "assistant", "content": answer})
    with st.chat_message("assistant"):
        st.write(answer)