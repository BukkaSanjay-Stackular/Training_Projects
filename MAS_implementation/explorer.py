#!/usr/bin/env python3
"""
========================================
CONTEXT LIMIT & RAG/MAS EXPLORER
========================================

Shows:
1. Context limit for neural-chat:7b
2. What the RAG retrieves
3. What the MAS sends to the model
4. Context size analysis
"""

from memory_store import MemoryStore
from retriever import Retriever
import json

# ========================================
# CONTEXT LIMIT INFO
# ========================================

print("\n" + "="*70)
print("🧠 NEURAL-CHAT:7B CONTEXT LIMIT")
print("="*70)

print("""
📊 MODEL SPECIFICATIONS:
   Model: neural-chat:7b
   Parameters: 7 Billion
   Context Window: 4,096 tokens
   
   What is a token?
   - Word: ~1.3 tokens
   - Sentence: ~10-15 tokens
   - Paragraph: ~50-100 tokens
   
   Practical Limits:
   - 4,096 tokens total available
   - System prompt: ~50 tokens
   - User question: ~20 tokens (average)
   - Remaining for context: ~3,900 tokens
   - Remaining for response: ~1,000 tokens
   
   Real Context Available: ~2,800-3,000 tokens
   
   In Words: ~2,000-2,300 words of context
""")

# ========================================
# CREATE DEMO MEMORY
# ========================================

print("\n" + "="*70)
print("📚 BUILDING DEMO MEMORY STORE")
print("="*70)

memory = MemoryStore()

# Add facts
facts_list = [
    "User name is Sanjay",
    "User likes Python programming",
    "User is learning AI and Machine Learning",
    "User works as a software engineer",
    "User enjoys building AI systems",
    "User's favorite framework is PyTorch",
    "User prefers working with large language models",
    "User is interested in prompt engineering",
]

for fact in facts_list:
    memory.add_fact(fact)

print(f"\n✓ Added {len(facts_list)} facts to memory")
print(f"  Sample facts:")
for fact in facts_list[:3]:
    print(f"    • {fact}")

# Add conversations
convos_list = [
    ("I love Python", "That's great! Python is excellent for AI."),
    ("What's your favorite language?", "Python for its readability and versatility."),
    ("How do you build AI systems?", "Using LLMs, prompt engineering, and memory systems."),
    ("What about machine learning?", "ML is foundational for understanding deep learning."),
]

for user_msg, assistant_msg in convos_list:
    memory.add_conversation(user_msg, assistant_msg)

print(f"\n✓ Added {len(convos_list)} conversations to memory")
print(f"  Sample conversations:")
for i, (user_msg, _) in enumerate(convos_list[:2], 1):
    print(f"    [{i}] User: {user_msg}")

# ========================================
# RAG DEMONSTRATION
# ========================================

print("\n" + "="*70)
print("🔍 RAG (RETRIEVAL-AUGMENTED GENERATION) PROCESS")
print("="*70)

retriever = Retriever(memory)

# Example query
test_query = "What programming languages do I like?"

print(f"\n🗣️  USER QUERY: \"{test_query}\"")
print(f"\nQuery length: {len(test_query)} characters, ~{len(test_query)/4} tokens")

# Step 1: Retrieve facts
print("\n" + "-"*70)
print("STEP 1️⃣: RETRIEVE RELEVANT FACTS (from memory)")
print("-"*70)

retrieved_facts = retriever.retrieve_facts(test_query)
print(f"\n📝 Retrieved {len(retrieved_facts)} matching facts:")
for i, fact in enumerate(retrieved_facts, 1):
    tokens = len(fact) / 4  # Rough estimate: 4 chars per token
    print(f"   [{i}] {fact}")
    print(f"       ~{tokens:.0f} tokens")

total_facts_tokens = sum(len(fact)/4 for fact in retrieved_facts)

# Step 2: Retrieve conversations
print("\n" + "-"*70)
print("STEP 2️⃣: RETRIEVE RELEVANT CONVERSATIONS (from memory)")
print("-"*70)

retrieved_convos = retriever.retrieve_conversations(test_query)
print(f"\n💬 Retrieved {len(retrieved_convos)} matching conversations:")
for i, convo in enumerate(retrieved_convos, 1):
    user_msg = convo['user']
    assistant_msg = convo['assistant']
    tokens = (len(user_msg) + len(assistant_msg)) / 4
    print(f"   [{i}] Q: {user_msg}")
    print(f"        A: {assistant_msg}")
    print(f"       ~{tokens:.0f} tokens")

total_convos_tokens = sum((len(c['user']) + len(c['assistant']))/4 for c in retrieved_convos)

# ========================================
# MAS PROMPT CONSTRUCTION
# ========================================

print("\n" + "="*70)
print("✏️  MAS (MEMORY-AUGMENTED SYSTEM) PROMPT CONSTRUCTION")
print("="*70)

# Build context
facts_context = retriever.build_facts_context(retrieved_facts)
convos_context = retriever.build_conversations_context(retrieved_convos)

# Full prompt
system_prompt = """You are a helpful AI assistant with access to user information and past conversations."""

full_prompt = f"""{system_prompt}

CONTEXT:

RELEVANT FACTS ABOUT THE USER:
{facts_context}

RELEVANT PAST CONVERSATIONS:
{convos_context}

---

Now answer the following question. Be helpful, friendly, and use the context provided.

Question: {test_query}
Answer:"""

print("\n" + "-"*70)
print("FULL PROMPT THAT GOES TO THE MODEL:")
print("-"*70)
print(full_prompt)

# ========================================
# CONTEXT SIZE ANALYSIS
# ========================================

print("\n" + "="*70)
print("📊 CONTEXT SIZE ANALYSIS")
print("="*70)

system_tokens = len(system_prompt) / 4
context_tokens = (len(facts_context) + len(convos_context)) / 4
question_tokens = len(test_query) / 4
total_input_tokens = len(full_prompt) / 4

print(f"""
Token Breakdown:
  1. System prompt:      ~{system_tokens:.0f} tokens
  2. Facts context:      ~{total_facts_tokens:.0f} tokens
  3. Conversations:      ~{total_convos_tokens:.0f} tokens
  4. Question:           ~{question_tokens:.0f} tokens
  ─────────────────────────────
  Total input:           ~{total_input_tokens:.0f} tokens

Available in 4,096 token window:
  - Used by input:       ~{total_input_tokens:.0f} tokens ({total_input_tokens/40.96:.1f}%)
  - Available for answer:~{4096 - total_input_tokens:.0f} tokens ({(4096-total_input_tokens)/40.96:.1f}%)
""")

# ========================================
# MEMORY SCALING
# ========================================

print("\n" + "="*70)
print("📈 MEMORY SCALING & CONTEXT LIMITS")
print("="*70)

print("""
How much memory can fit?
─────────────────────────────────────────

Current Setup:
  Facts: 8 facts    (~40 tokens)
  Conversations: 4 conversations (~100 tokens)
  Total Memory: ~150 tokens

Available for context: ~3,000 tokens

Maximum Scaling (rough estimates):
  - Can fit ~200-250 facts easily
  - Can fit ~50-75 conversations easily
  - Can fit ~1,500 more tokens of context
  
  Total: Could handle 10,000+ facts
         Could handle 1,000+ conversations
         
But with larger memory, need better retrieval:
  - Keyword matching works for small memory
  - For 100+ facts, consider: semantic search
  - For 1000+ conversations, consider: summarization
""")

# ========================================
# KEY INSIGHTS
# ========================================

print("\n" + "="*70)
print("🔑 KEY INSIGHTS")
print("="*70)

print("""
1️⃣ CONTEXT WINDOW (4,096 tokens):
   - Neural-chat:7b has 4,096 token limit
   - Similar to GPT-3.5-turbo's original limit
   - About 2,000-2,300 words total
   
2️⃣ RAG (Retrieval):
   - Only RELEVANT facts/conversations sent to model
   - Facts matching query keywords: retrieved
   - Irrelevant facts: NOT sent (saves tokens!)
   - For this query, only ~150 tokens used
   - Freed up ~2,850 tokens for other context/response
   
3️⃣ MAS (Memory-Augmented):
   - System always has full memory in memory_store
   - But only RETRIEVED portion sent to LLM
   - This is the secret: selective context!
   - Allows scaling without hitting context limit
   
4️⃣ OPTIMIZATION:
   - Better retrieval = better context
   - Current: keyword-based (exact matching)
   - Better: semantic search (concept matching)
   - Best: learned retrieval (AI learns what's relevant)
""")

# ========================================
# PRACTICAL TIPS
# ========================================

print("\n" + "="*70)
print("💡 PRACTICAL TIPS")
print("="*70)

print("""
To explore further:

1. 🔬 See what gets retrieved:
   $ python explorer.py  (this script)
   
2. 🧪 Run with more memory:
   - Add 100+ facts to memory_store.py
   - See how retrieval handles it
   
3. 📊 Monitor context usage:
   - Modify agent.py to print token counts
   - See real token usage patterns
   
4. 🚀 Upgrade retrieval:
   - Implement semantic search
   - Use embeddings for better matching
   - Use TF-IDF for smarter ranking
   
5. 🔮 Future enhancements:
   - Summarize old conversations (free tokens!)
   - Use only most recent relevant facts
   - Implement compression algorithms
""")

print("\n" + "="*70)
print("✓ RAG/MAS CONTEXT EXPLORER COMPLETE")
print("="*70 + "\n")
