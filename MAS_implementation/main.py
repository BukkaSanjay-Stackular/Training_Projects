#!/usr/bin/env python3
"""
========================================
MEMORY-AUGMENTED SYSTEM (MAS)
Main Interactive CLI
========================================

This is the entry point for the MAS.
It provides an interactive loop where users can:
  1. Ask questions
  2. See retrieved memory
  3. Watch the LLM process
  4. Build conversation history
"""

from agent import ask, initialize_memory, memory, OLLAMA_BASE_URL, MODEL
import sys

def print_header():
    """Print welcome header."""
    print("\n" + "="*60)
    print("🧠 MEMORY-AUGMENTED SYSTEM (MAS)")
    print("   Powered by Ollama (Local LLM)")
    print("="*60)
    print(f"\n📡 Configuration:")
    print(f"   Model: {MODEL}")
    print(f"   Ollama URL: {OLLAMA_BASE_URL}")
    print(f"\n💡 Usage:")
    print(f"   • Type your question and press Enter")
    print(f"   • Type 'memory' to see all stored memory")
    print(f"   • Type 'clear' to reset memory")
    print(f"   • Type 'exit' or 'quit' to stop")
    print("\n" + "="*60)

def show_all_memory():
    """Display all stored memory (facts + conversations)."""
    print("\n" + "="*60)
    print("📚 COMPLETE MEMORY STORE")
    print("="*60)
    
    facts = memory.get_facts()
    conversations = memory.get_conversations()
    
    print(f"\n=== FACTS ({len(facts)} total) ===")
    if facts:
        for i, fact in enumerate(facts, 1):
            print(f"  {i}. {fact}")
    else:
        print("  (Empty)")
    
    print(f"\n=== CONVERSATIONS ({len(conversations)} total) ===")
    if conversations:
        for i, convo in enumerate(conversations, 1):
            print(f"\n  [{i}]")
            print(f"      Q: {convo['user']}")
            print(f"      A: {convo['assistant']}")
    else:
        print("  (Empty)")
    print()

def clear_memory():
    """Reset the memory store."""
    memory.facts = []
    memory.conversations = []
    print("\n✓ Memory cleared!")
    initialize_memory()

def main():
    """
    Main CLI loop.
    Handles user input and routes to appropriate functions.
    """
    print_header()
    
    # Initialize with some demo memory
    print("\n⏳ Loading initial memory...")
    initialize_memory()
    
    print("\n" + "="*60)
    print("System ready! Enter your first question...")
    print("="*60 + "\n")
    
    while True:
        try:
            # Get user input
            user_input = input("\n🗣️  You: ").strip()
            
            if not user_input:
                print("   (Please enter something)")
                continue
            
            # Handle special commands
            if user_input.lower() in ['exit', 'quit', 'q']:
                print("\n👋 Goodbye!")
                sys.exit(0)
            
            elif user_input.lower() == 'memory':
                show_all_memory()
                continue
            
            elif user_input.lower() == 'clear':
                clear_memory()
                continue
            
            # Regular query - send to agent
            else:
                response = ask(user_input)
                print(f"\n🤖 Assistant: {response}")
        
        except KeyboardInterrupt:
            print("\n\n👋 Interrupted. Goodbye!")
            sys.exit(0)
        except Exception as e:
            print(f"\n❌ Error: {e}")
            continue

if __name__ == "__main__":
    main()
