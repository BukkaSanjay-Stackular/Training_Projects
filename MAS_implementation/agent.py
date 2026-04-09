import requests
import json
from memory_store import MemoryStore
from retriever import Retriever

# ========================================
# AGENT CONFIGURATION
# ========================================
OLLAMA_BASE_URL = "http://localhost:11434"
MODEL = "neural-chat:7b"

# Initialize components
memory = MemoryStore()
retriever = Retriever(memory)

# ========================================
# PRELOAD MEMORY
# ========================================
def initialize_memory():
    """
    Load some initial facts and conversation history
    for testing and demonstration.
    """
    print("\n📚 INITIALIZING MEMORY STORE...")
    
    # Add some facts
    memory.add_fact("User name is Sanjay")
    memory.add_fact("User likes Python")
    memory.add_fact("User is learning AI and Machine Learning")
    
    # Add conversation history
    memory.add_conversation(
        "I love Python",
        "That's great! Python is excellent for data science and AI."
    )
    memory.add_conversation(
        "What's your favorite language?",
        "As an AI, I appreciate Python for its readability and versatility."
    )
    
    print("\n=== STORED FACTS ===")
    for fact in memory.get_facts():
        print(f"  • {fact}")
    
    print("\n=== STORED CONVERSATIONS ===")
    for convo in memory.get_conversations():
        print(f"  User: {convo['user']}")
        print(f"  Assistant: {convo['assistant']}")
    print()

# ========================================
# CORE AGENT FUNCTION
# ========================================
def ask(query):
    """
    Main agent function that:
    1. Retrieves relevant memory
    2. Builds context
    3. Constructs prompt
    4. Calls Ollama LLM
    5. Updates memory with new conversation
    
    Args:
        query (str): User's question
    
    Returns:
        str: LLM response
    """
    
    print(f"\n{'='*60}")
    print(f"USER QUERY: {query}")
    print(f"{'='*60}")
    
    # --------- STEP 1: RETRIEVE MEMORY ---------
    print("\n📖 STEP 1: RETRIEVING RELEVANT MEMORY...")
    facts = retriever.retrieve_facts(query)
    convos = retriever.retrieve_conversations(query)
    
    print("\n=== RETRIEVED FACTS ===")
    if facts:
        for fact in facts:
            print(f"  ✓ {fact}")
    else:
        print("  (No relevant facts found)")
    
    print("\n=== RETRIEVED CONVERSATIONS ===")
    if convos:
        for convo in convos:
            print(f"  Q: {convo['user']}")
            print(f"  A: {convo['assistant']}")
    else:
        print("  (No relevant conversations found)")
    
    # --------- STEP 2: BUILD CONTEXT ---------
    print("\n🔗 STEP 2: BUILDING CONTEXT...")
    
    facts_text = "\n".join([f"- {fact}" for fact in facts]) if facts else "No relevant facts."
    convos_text = ""
    for convo in convos:
        convos_text += f"\nUser: {convo['user']}\nAssistant: {convo['assistant']}\n"
    
    context = f"""
RELEVANT FACTS ABOUT THE USER:
{facts_text}

RELEVANT PAST CONVERSATIONS:
{convos_text if convos_text else "No relevant conversations."}
"""
    
    # --------- STEP 3: CONSTRUCT PROMPT ---------
    print("\n✏️  STEP 3: CONSTRUCTING PROMPT...")
    
    prompt = f"""You are a helpful AI assistant with access to user information and past conversations.

CONTEXT:
{context}

---

Now answer the following question. Be helpful, friendly, and use the context provided.

Question: {query}
Answer:"""
    
    print("\n=== PROMPT SENT TO MODEL ===")
    print(prompt)
    print()
    
    # --------- STEP 4: CALL OLLAMA ---------
    print("\n🤖 STEP 4: CALLING OLLAMA MODEL...")
    print(f"Model: {MODEL}")
    print(f"URL: {OLLAMA_BASE_URL}/api/generate")
    
    try:
        response = requests.post(
            f"{OLLAMA_BASE_URL}/api/generate",
            json={
                "model": MODEL,
                "prompt": prompt,
                "stream": False,
                "temperature": 0.7
            },
            timeout=60
        )
        response.raise_for_status()
        result = response.json()
        answer = result.get("response", "").strip()
        
    except requests.exceptions.ConnectionError:
        answer = "[ERROR] Cannot connect to Ollama. Make sure Ollama is running at " + OLLAMA_BASE_URL
    except Exception as e:
        answer = f"[ERROR] {str(e)}"
    
    print("\n=== MODEL RESPONSE ===")
    print(answer)
    print()
    
    # --------- STEP 5: UPDATE MEMORY ---------
    print("\n💾 STEP 5: UPDATING MEMORY...")
    memory.add_conversation(query, answer)
    print("✓ Conversation added to memory")
    print()
    
    return answer
