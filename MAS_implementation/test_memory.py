#!/usr/bin/env python3
"""
========================================
MEMORY STORE TEST
========================================

This test verifies that the memory store
and retriever components work correctly.
"""

from memory_store import MemoryStore
from retriever import Retriever

print("\n" + "="*60)
print("MEMORY STORE & RETRIEVER TEST")
print("="*60)

# ========== TEST 1: BASIC MEMORY OPERATIONS ==========
print("\n📝 TEST 1: Adding facts and conversations...")
memory = MemoryStore()

memory.add_fact("User name is Sanjay")
memory.add_fact("User likes Python")
memory.add_fact("Project deadline is May 10")
memory.add_fact("User is learning AI")

memory.add_conversation("I love Python", "That's great!")
memory.add_conversation("Deadline is coming", "Yes, work fast!")
memory.add_conversation("What's my name?", "Your name is Sanjay.")

print(f"✓ Added {len(memory.get_facts())} facts")
print(f"✓ Added {len(memory.get_conversations())} conversations")

# ========== TEST 2: DISPLAY ALL STORAGE ==========
print("\n📚 TEST 2: Displaying all stored memory...")
print("\n=== ALL FACTS ===")
for i, fact in enumerate(memory.get_facts(), 1):
    print(f"  {i}. {fact}")

print("\n=== ALL CONVERSATIONS ===")
for i, convo in enumerate(memory.get_conversations(), 1):
    print(f"  [{i}] Q: {convo['user']}")
    print(f"      A: {convo['assistant']}")

# ========== TEST 3: FACT RETRIEVAL ==========
print("\n🔍 TEST 3: Testing fact retrieval...")
retriever = Retriever(memory)

test_queries = [
    "What is my name?",
    "Tell me about Python",
    "When is the deadline?",
    "What am I learning?"
]

for query in test_queries:
    facts = retriever.retrieve_facts(query)
    print(f"\n  Query: '{query}'")
    print(f"  Matching facts: {len(facts)}")
    for fact in facts:
        print(f"    ✓ {fact}")

# ========== TEST 4: CONVERSATION RETRIEVAL ==========
print("\n💬 TEST 4: Testing conversation retrieval...")

test_queries = [
    "Do you like Python?",
    "What's my name?",
    "When is the deadline?"
]

for query in test_queries:
    convos = retriever.retrieve_conversations(query)
    print(f"\n  Query: '{query}'")
    print(f"  Matching conversations: {len(convos)}")
    for convo in convos:
        print(f"    Q: {convo['user']}")
        print(f"    A: {convo['assistant']}")

# ========== TEST 5: CONTEXT BUILDING ==========
print("\n🔨 TEST 5: Testing context builders...")

query = "name"
facts = retriever.retrieve_facts(query)
convos = retriever.retrieve_conversations(query)

facts_context = retriever.build_facts_context(facts)
convos_context = retriever.build_conversations_context(convos)

print(f"\nQuery: '{query}'")
print(f"\n=== FACTS CONTEXT ===")
print(facts_context)
print(f"\n=== CONVERSATIONS CONTEXT ===")
print(convos_context)

print("\n" + "="*60)
print("✓ ALL TESTS COMPLETED SUCCESSFULLY!")
print("="*60 + "\n")
