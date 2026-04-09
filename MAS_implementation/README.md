# 🧠 Memory-Augmented System (MAS) with Ollama

A complete, beginner-friendly implementation of a **Memory-Augmented System** that uses a local LLM (via Ollama) to interact with users while maintaining conversation and fact memory.

## 📋 Project Structure

```
MAS_implementation/
├── memory_store.py      # Core memory storage (facts & conversations)
├── retriever.py         # Retrieval module (keyword-based searching)
├── agent.py             # Main agent logic (handles all MAS workflow)
├── main.py              # Interactive CLI entry point
├── test_memory.py       # Comprehensive memory tests
└── README.md            # This file
```

## 🎯 Features

✅ **Local LLM Integration** - Uses Ollama with `neural-chat:7b` model  
✅ **Fact Memory** - Stores and retrieves user facts  
✅ **Conversation Memory** - Maintains conversation history  
✅ **Keyword-based Retrieval** - Efficiently finds relevant memory  
✅ **Full Debug Output** - See exactly what's happening at each step  
✅ **Interactive CLI** - User-friendly command loop  
✅ **Well-Commented Code** - Easy to understand and modify  

## 🚀 Quick Start

### Prerequisites

1. **Python 3.8+** installed on your system
2. **Ollama** installed and running locally
3. **neural-chat:7b** model downloaded in Ollama

### Step 1: Install Ollama

Download Ollama from: https://ollama.ai

### Step 2: Pull the Model

```bash
ollama pull neural-chat:7b
```

### Step 3: Start Ollama Server

```bash
ollama serve
```

This starts the Ollama server on `http://localhost:11434` (default port).

### Step 4: Install Python Dependencies

```bash
pip install requests
```

(The project uses only `requests` library for API calls - no heavy dependencies!)

### Step 5: Run Tests

Verify everything works with the test suite:

```bash
python test_memory.py
```

**Expected Output:**
- Shows memory storage working
- Demonstrates fact retrieval
- Shows conversation retrieval
- Verifies context building

### Step 6: Run the Interactive System

Start the MAS CLI:

```bash
python main.py
```

## 🎮 Using the System

### Interactive Commands

Once the system starts, you can:

1. **Ask a Question**
   ```
   🗣️  You: What is my name?
   ```
   The system will:
   - Retrieve relevant facts from memory
   - Retrieve relevant past conversations
   - Display everything it's looking at
   - Send a prompt to the LLM
   - Show the model's response
   - Add the exchange to memory

2. **View All Memory**
   ```
   🗣️  You: memory
   ```
   Shows all stored facts and conversations.

3. **Clear Memory** (Start Fresh)
   ```
   🗣️  You: clear
   ```
   Clears all memory and reloads initial facts.

4. **Exit**
   ```
   🗣️  You: exit
   ```
   or `quit` or `q`

## 📊 Example Session

```
===================================================
🧠 MEMORY-AUGMENTED SYSTEM (MAS)
   Powered by Ollama (Local LLM)
===================================================

Configuration:
   Model: neural-chat:7b
   Ollama URL: http://localhost:11434

Usage:
   • Type your question and press Enter
   • Type 'memory' to see all stored memory
   • Type 'clear' to reset memory
   • Type 'exit' or 'quit' to stop

===================================================

⏳ Loading initial memory...

🗣️  You: What is my name?

============================================================
USER QUERY: What is my name?
============================================================

📖 STEP 1: RETRIEVING RELEVANT MEMORY...

=== RETRIEVED FACTS ===
  ✓ User name is Sanjay

=== RETRIEVED CONVERSATIONS ===
  (No relevant conversations found)

🔗 STEP 2: BUILDING CONTEXT...

✏️  STEP 3: CONSTRUCTING PROMPT...

=== PROMPT SENT TO MODEL ===
You are a helpful AI assistant with access to user information and past conversations.

CONTEXT:
RELEVANT FACTS ABOUT THE USER:
- User name is Sanjay

RELEVANT PAST CONVERSATIONS:
No relevant past conversations.

---

Now answer the following question. Be helpful, friendly, and use the context provided.

Question: What is my name?
Answer:

🤖 STEP 4: CALLING OLLAMA MODEL...
Model: neural-chat:7b
URL: http://localhost:11434/api/generate

=== MODEL RESPONSE ===
Your name is Sanjay.

💾 STEP 5: UPDATING MEMORY...
✓ Conversation added to memory

🤖 Assistant: Your name is Sanjay.
```

## 🔍 How MAS Works

### Architecture Flow

```
User Query
    ↓
[Retriever] - Search memory for facts & conversations
    ↓
[Context Builder] - Format retrieved data
    ↓
[Prompt Constructor] - Build LLM prompt with context
    ↓
[Ollama API] - Send to neural-chat:7b model
    ↓
[Response Parser] - Extract model's answer
    ↓
[Memory Update] - Store Q&A in conversation history
    ↓
Display Response to User
```

### Memory Components

1. **Fact Memory**
   - Static user information
   - World knowledge
   - Preferences
   - Example: "User likes Python"

2. **Conversation Memory**
   - Past user questions
   - System responses
   - Builds context over time
   - Helps with follow-up questions

3. **Retrieval Strategy**
   - Keyword-based matching (case-insensitive)
   - Matches any word from the query
   - Simple but effective for small contexts

## 📝 File Explanations

### `memory_store.py`
Core memory storage with two memory types:
- `add_fact()` - Add static facts
- `add_conversation()` - Add Q&A pairs
- `search_facts()` - Find relevant facts
- `search_conversations()` - Find relevant conversations

### `retriever.py`
Handles memory retrieval and context formatting:
- `retrieve_facts()` - Get matching facts
- `retrieve_conversations()` - Get matching conversations
- `build_facts_context()` - Format facts for LLM
- `build_conversations_context()` - Format conversations for LLM

### `agent.py`
Main MAS logic with complete debug flow:
- `initialize_memory()` - Load initial facts/conversations
- `ask()` - Core function that runs the full MAS pipeline:
  1. Retrieve memory
  2. Build context
  3. Construct prompt
  4. Call Ollama
  5. Update memory

### `main.py`
Interactive CLI interface:
- Prompt user for input
- Handle special commands (memory, clear, exit)
- Call agent for regular queries
- Display responses

### `test_memory.py`
Comprehensive test suite for all components:
- Tests memory operations
- Tests fact retrieval
- Tests conversation retrieval
- Tests context building

## 🐛 Troubleshooting

### "Cannot connect to Ollama"
**Problem:** Error message about connecting to localhost:11434

**Solution:**
```bash
# Make sure Ollama is running
ollama serve

# Or check if model is available
ollama list

# Make sure neural-chat:7b is installed
ollama pull neural-chat:7b
```

### "ModuleNotFoundError: No module named 'requests'"
**Solution:**
```bash
pip install requests
```

### "Model not found" error
**Solution:**
```bash
ollama pull neural-chat:7b
```

### Empty Responses from Model
**Problem:** Model returns empty text

**Solution:**
- Check model is responding: `curl http://localhost:11434/api/generate -d '{"model":"neural-chat:7b","prompt":"Hello"}'`
- Try restarting Ollama
- Try a different query

## 🔧 Customization

### Change the Model
Edit `agent.py` line 10:
```python
MODEL = "neural-chat:7b"  # Change to any model you have
```

### Change Ollama URL
Edit `agent.py` line 9:
```python
OLLAMA_BASE_URL = "http://localhost:11434"  # Change if Ollama is on different host
```

### Add Initial Facts
Edit `agent.py` in the `initialize_memory()` function:
```python
memory.add_fact("Your custom fact here")
```

### Modify Retrieval Strategy
Edit `memory_store.py` `search_facts()` and `search_conversations()` methods to implement different matching strategies (fuzzy matching, semantic similarity, etc.)

## 🎓 Learning Points

This project demonstrates:

1. **Memory Systems** - How to store and retrieve information
2. **LLM Integration** - Calling external APIs programmatically
3. **Simple NLP** - Keyword-based text matching
4. **Context Management** - Building useful prompts for LLMs
5. **Modular Design** - Clean separation of concerns
6. **Debug Output** - Transparency in AI systems

## 📈 Future Enhancements

- **Semantic Retrieval** - Use embeddings instead of keywords
- **Summarization** - Compress long conversation history
- **Multi-turn Context** - Better handling of follow-up questions
- **Structured Queries** - SQL-like memory queries
- **Database Backend** - Persistent storage instead of in-memory
- **Advanced NLP** - Named entity recognition, intent classification
- **Web API** - REST API wrapper around the system

## 📄 License

MIT License - Use freely for learning and projects!

## 🤝 Support

If you have issues:

1. Check the Troubleshooting section above
2. Verify Ollama is running: `curl http://localhost:11434/api/tags`
3. Check Python version: `python --version` (needs 3.8+)
4. Run tests: `python test_memory.py`

---

**Happy Building! 🚀**
