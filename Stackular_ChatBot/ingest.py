from sentence_transformers import SentenceTransformer
import chromadb

# Configuration for chunking
CHUNK_SIZE = 500
CHUNK_OVERLAP = 100

# Load embedding model
model = SentenceTransformer("BAAI/bge-small-en")

# Use persistent storage so data is available across runs
client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection(name="stackular")

# Read text file
with open("stackular_chatbot_data.txt", "r", encoding="utf-8") as f:
    text = f.read()

# Function for chunking with overlap
def chunk_text(text, size, overlap):
    chunks = []
    start = 0
    length = len(text)

    while start < length:
        end = start + size
        chunk = text[start:end]
        chunks.append(chunk.strip())
        start += size - overlap

    return chunks

chunks = chunk_text(text, CHUNK_SIZE, CHUNK_OVERLAP)

# Remove very small chunks
chunks = [c for c in chunks if len(c) > 50]

# Generate embeddings for all chunks
embeddings = model.encode(chunks).tolist()

ids = [str(i) for i in range(len(chunks))]

# Store data in ChromaDB
collection.add(
    documents=chunks,
    embeddings=embeddings,
    ids=ids
)

print(f"Stored {len(chunks)} chunks in ChromaDB")