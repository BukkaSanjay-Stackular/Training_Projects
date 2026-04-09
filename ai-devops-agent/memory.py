import chromadb
from sentence_transformers import SentenceTransformer

# init
client = chromadb.Client()
collection = client.get_or_create_collection(name="errors")

model = SentenceTransformer("all-MiniLM-L6-v2")


# 🔧 Store memory
def store_error_solution(error, solution):
    try:
        if not error or not solution:
            return

        error = str(error).strip()
        solution = str(solution).strip()

        if not error or not solution:
            return

        embedding = model.encode(error).tolist()

        collection.add(
            documents=[solution],
            embeddings=[embedding],
            ids=[error[:100]]  # prevent empty/long ID
        )

        print("💾 Stored in memory")

    except Exception as e:
        print("⚠️ Memory store failed:", e)


# 🔍 Search memory
def search_similar_error(error):
    try:
        embedding = model.encode(error).tolist()

        results = collection.query(
            query_embeddings=[embedding],
            n_results=1
        )

        if results["documents"] and results["documents"][0]:
            return results["documents"][0][0]

        return None

    except Exception as e:
        print("⚠️ Memory search failed:", e)
        return None