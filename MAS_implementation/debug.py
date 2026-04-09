#!/usr/bin/env python3
"""
========================================
DEBUG MODE: See Context & Tokens
========================================

Shows exactly what MAS sends to Ollama with token counts.
"""

from agent import memory, retriever, initialize_memory, OLLAMA_BASE_URL, MODEL
import sys

def count_tokens(text):
    """Rough token count (4 chars ≈ 1 token)"""
    return len(text) / 4

def debug_ask(query):
    """
    Same as ask() but with DETAILED context analysis.
    Shows every byte going to the LLM.
    """
    
    print(f"\n{'='*70}")
    print(f"QUERY: {query}")
    print(f"{'='*70}")
    
    # Step 1: Retrieve
    print("\n[STEP 1] 🔍 RETRIEVING FROM MEMORY")
    facts = retriever.retrieve_facts(query)
    convos = retriever.retrieve_conversations(query)
    
    print(f"\n  Facts retrieved: {len(facts)}")
    for fact in facts:
        tokens = count_tokens(fact)
        print(f"    • {fact} (~{tokens:.0f} tokens)")
    
    print(f"\n  Conversations retrieved: {len(convos)}")
    for convo in convos:
        tokens = count_tokens(convo['user'] + convo['assistant'])
        print(f"    Q: {convo['user']}")
        print(f"    A: {convo['assistant']}")
        print(f"    (~{tokens:.0f} tokens)")
    
    # Step 2: Build context
    print("\n[STEP 2] 🔗 BUILDING CONTEXT")
    
    facts_text = "\n".join([f"- {fact}" for fact in facts]) if facts else "No relevant facts."
    convos_text = ""
    for convo in convos:
        convos_text += f"\nUser: {convo['user']}\nAssistant: {convo['assistant']}\n"
    
    facts_tokens = count_tokens(facts_text)
    convos_tokens = count_tokens(convos_text)
    
    print(f"\n  Facts context:\n{facts_text}")
    print(f"  Tokens: ~{facts_tokens:.0f}")
    
    print(f"\n  Conversations context:\n{convos_text if convos_text else 'None'}")
    print(f"  Tokens: ~{convos_tokens:.0f}")
    
    # Step 3: Build full prompt
    print("\n[STEP 3] ✏️  CONSTRUCTING FULL PROMPT")
    
    system_instruction = "You are a helpful AI assistant with access to user information and past conversations."
    
    full_prompt = f"""You are a helpful AI assistant with access to user information and past conversations.

CONTEXT:

RELEVANT FACTS ABOUT THE USER:
{facts_text}

RELEVANT PAST CONVERSATIONS:
{convos_text if convos_text else "No relevant conversations."}

---

Now answer the following question. Be helpful, friendly, and use the context provided.

Question: {query}
Answer:"""
    
    system_tokens = count_tokens(system_instruction)
    query_tokens = count_tokens(query)
    total_tokens = count_tokens(full_prompt)
    
    print(f"\n  System prompt: ~{system_tokens:.0f} tokens")
    print(f"  Query: ~{query_tokens:.0f} tokens")
    print(f"  Facts context: ~{facts_tokens:.0f} tokens")
    print(f"  Conversations context: ~{convos_tokens:.0f} tokens")
    print(f"  {'─'*50}")
    print(f"  TOTAL PROMPT: ~{total_tokens:.0f} tokens")
    print(f"  Available window: 4,096 tokens")
    print(f"  Usage: {total_tokens/40.96:.1f}%")
    print(f"  Remaining: ~{4096 - total_tokens:.0f} tokens for response")
    
    # Step 4: Show the actual prompt
    print("\n[STEP 4] 📋 FULL PROMPT TO BE SENT:")
    print(f"\n{'-'*70}")
    print(full_prompt)
    print(f"{'-'*70}\n")
    
    # Step 5: Show what model will do
    print("[STEP 5] 🤖 MODEL WILL:")
    print(f"  - Receive ~{total_tokens:.0f} tokens of context + prompt")
    print(f"  - Have ~{4096 - total_tokens:.0f} tokens left for response")
    print(f"  - Use neural-chat:7b (7B parameters)")
    print(f"  - Running at: {OLLAMA_BASE_URL}")
    print()

def main():
    """Interactive debug session."""
    print_header()
    
    # Initialize
    print("\n⏳ Loading memory...")
    initialize_memory()
    
    print("\n" + "="*70)
    print("💡 DEBUG MODE: Type queries to see context analysis")
    print("="*70 + "\n")
    
    while True:
        try:
            query = input("\n🗣️  You: ").strip()
            
            if not query:
                continue
            
            if query.lower() in ['exit', 'quit', 'q']:
                print("👋 Bye!")
                sys.exit(0)
            
            elif query.lower() == 'memory':
                show_all_memory()
                continue
            
            debug_ask(query)
            
        except KeyboardInterrupt:
            print("\n👋 Bye!")
            sys.exit(0)
        except Exception as e:
            print(f"❌ Error: {e}")

def print_header():
    print("\n" + "="*70)
    print("🔬 MAS DEBUG MODE - See Context & Tokens")
    print("="*70)
    print(f"\nModel: {MODEL}")
    print(f"URL: {OLLAMA_BASE_URL}")
    print(f"Context Window: 4,096 tokens")
    print(f"Max Answer: ~2,000 words\n")

def show_all_memory():
    """Display all memory."""
    print("\n" + "="*70)
    print("📚 COMPLETE MEMORY")
    print("="*70)
    
    facts = memory.get_facts()
    convs = memory.get_conversations()
    
    print(f"\nFacts: {len(facts)}")
    for i, fact in enumerate(facts, 1):
        print(f"  {i}. {fact}")
    
    print(f"\nConversations: {len(convs)}")
    for i, conv in enumerate(convs, 1):
        print(f"  [{i}] Q: {conv['user']}")
        print(f"      A: {conv['assistant']}")

if __name__ == "__main__":
    main()
