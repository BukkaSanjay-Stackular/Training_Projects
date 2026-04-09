#!/usr/bin/env python3
"""Quick debug analysis of what gets sent to Ollama."""

from debug import debug_ask
from agent import initialize_memory, memory

initialize_memory()

print("\n\n" + "="*70)
print("SHOWING EXACT CONTEXT FOR SAMPLE QUERY")
print("="*70)

queries = [
    "What is my name?",
    "What do I like?",
    "Tell me about Python"
]

for query in queries:
    debug_ask(query)
    print("\n" + "="*70)
