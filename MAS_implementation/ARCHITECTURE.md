# 🏗️ MAS Architecture & Design

Complete technical documentation of the Memory-Augmented System architecture.

---

## 🎯 System Overview

The Memory-Augmented System (MAS) is a **local AI system** that combines:

1. **Memory Storage** - Persistent facts and conversation history
2. **Retrieval** - Finding relevant context from memory
3. **Context Building** - Formatting memory for the LLM
4. **LLM Integration** - Querying a local model via Ollama
5. **Conversation Loop** - Maintaining interactive dialogue

---

## 🗂️ Component Architecture

```
┌─────────────────────────────────────────┐
│         USER INTERACTION (main.py)       │
│     ┌──────────────────────────────┐    │
│     │  Interactive CLI Interface   │    │
│     │  • Parse user input          │    │
│     │  • Route commands            │    │
│     │  • Display results           │    │
│     └──────────────────────────────┘    │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│         AGENT ORCHESTRATION (agent.py)   │
│     ┌──────────────────────────────┐    │
│     │  ask(query)                  │    │
│     │  ├─ Retrieve memory          │    │
│     │  ├─ Build context            │    │
│     │  ├─ Construct prompt         │    │
│     │  ├─ Call LLM                 │    │
│     │  └─ Update memory            │    │
│     └──────────────────────────────┘    │
└──────────────┬──────────────────────────┘
               │
       ┌───────┴───────┬───────────┐
       ▼               ▼           ▼
  ┌────────┐    ┌──────────┐  ┌───────────┐
  │Memory  │    │Retriever │  │Ollama API │
  │Store   │    │          │  │           │
  │        │    │          │  │           │
  │        │◄───┤Searches  ├──► :11434    │
  │        │    │memory    │  │           │
  │        │    │          │  │           │
  └────────┘    └──────────┘  └───────────┘
```

---

## 📊 Data Flow Detailed

### Complete Query Processing Flow:

```
USER QUERY: "What is my name?"
    │
    ▼
┌─────────────────────────────────────────┐
│  Step 1: MEMORY RETRIEVAL                │
│  Query: "What is my name?"               │
│                                           │
│  Retriever.retrieve_facts(query):         │
│    • Split into keywords: ["what","is",   │
│      "my","name"]                         │
│    • Search fact memory with keywords     │
│    • Return matching facts                │
│                                           │
│  Result: ["User name is Sanjay"]          │
└─────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────┐
│  Step 2: CONTEXT BUILDING                │
│                                           │
│  Build facts context:                     │
│    - User name is Sanjay                  │
│    - User likes Python                    │
│    - User is learning AI                  │
│                                           │
│  Build conversations context:             │
│    Q: I love Python                       │
│    A: That's great!                       │
│                                           │
│  Result: Formatted context string         │
└─────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────┐
│  Step 3: PROMPT CONSTRUCTION              │
│                                           │
│  Create detailed prompt:                  │
│    * System instructions                  │
│    * User context/facts                   │
│    * Past conversations                   │
│    * User's actual question               │
│                                           │
│  Result: Complete prompt string           │
└─────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────┐
│  Step 4: LLM API CALL                    │
│                                           │
│  HTTP POST to Ollama:                     │
│    URL: http://localhost:11434/api/       │
│         generate                          │
│                                           │
│    JSON Body:                             │
│    {                                      │
│      "model": "neural-chat:7b",           │
│      "prompt": "...full prompt...",       │
│      "stream": false,                     │
│      "temperature": 0.7                   │
│    }                                      │
│                                           │
│  Result: Raw response from model          │
└─────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────┐
│  Step 5: RESPONSE PARSING                │
│                                           │
│  Extract from JSON:                       │
│    response.json()["response"]            │
│                                           │
│  Clean and trim text                      │
│                                           │
│  Result: Final answer text                │
└─────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────┐
│  Step 6: MEMORY UPDATE                   │
│                                           │
│  Store in conversation memory:            │
│    {                                      │
│      "user": "What is my name?",          │
│      "assistant": "Your name is Sanjay"   │
│    }                                      │
│                                           │
│  Result: Memory updated                   │
└─────────────────────────────────────────┘
    │
    ▼
DISPLAY RESPONSE TO USER
```

---

## 🔍 Memory Store Design

### Data Structures:

```python
# Facts Memory
facts: List[str]
[
    "User name is Sanjay",
    "User likes Python",
    "User is learning AI and Machine Learning"
]

# Conversation Memory
conversations: List[{user: str, assistant: str}]
[
    {
        "user": "I love Python",
        "assistant": "That's great! Python is..."
    },
    {
        "user": "What is my name?",
        "assistant": "Your name is Sanjay"
    }
]
```

### Search Algorithm (Keyword-Based):

```python
def search_facts(query: str) -> List[str]:
    """
    1. Lowercase both query and facts
    2. Split query into words
    3. For each fact:
       - Check if ANY query word appears in fact
       - If yes, add to results
    4. Return all matching facts
    """
    query_words = query.lower().split()
    results = []
    
    for fact in self.facts:
        if any(word in fact.lower() for word in query_words):
            results.append(fact)
    
    return results
```

**Time Complexity:** O(n × m × k)
- n = number of facts
- m = average words per query
- k = average characters per fact

**Space Complexity:** O(n) for results

---

## 🤖 Ollama Integration

### API Details:

**Endpoint:** `http://localhost:11434/api/generate`

**Request Body:**
```json
{
    "model": "neural-chat:7b",
    "prompt": "...full formatted prompt...",
    "stream": false,
    "temperature": 0.7
}
```

**Response:**
```json
{
    "model": "neural-chat:7b",
    "created_at": "2024-12-19T10:30:45Z",
    "response": "Your name is Sanjay. Based on...",
    "done": true,
    "context": [...],
    "total_duration": 5123456789,
    "load_duration": 234567890,
    "prompt_eval_duration": 123456789,
    "eval_duration": 789012345,
    "eval_count": 42,
    "prompt_eval_count": 128
}
```

### Model Choice: neural-chat:7b

**Why this model?**
- ✅ 7 billion parameters (manageable on consumer hardware)
- ✅ Good performance for chat tasks
- ✅ Fast inference (runs locally)
- ✅ Available via Ollama
- ✅ No internet required (privacy)
- ✅ No API costs

**Alternatives:**
- `mistral:7b` - Good quality, fast
- `llama2:7b` - Solid general-purpose
- `neural-chat:13b` - Better but slower
- `dolphin-mixtral` - Larger, more capable

---

## 📝 Prompt Engineering

### System Prompt Template:

```
You are a helpful AI assistant with access to user information and past conversations.

CONTEXT:

RELEVANT FACTS ABOUT THE USER:
- [Fact 1]
- [Fact 2]
- ...

RELEVANT PAST CONVERSATIONS:
[Previous Q&A exchanges]

---

Now answer the following question. Be helpful, friendly, and use the context provided.

Question: [User's actual question]
Answer:
```

### Why This Structure?

1. **System Instructions** - Defines assistant role
2. **Facts Section** - User information
3. **Conversation History** - Context from past interactions
4. **Divider** - Separates context from question
5. **User Question** - Clear what needs answering
6. **Answer Prompt** - Guides model to respond

---

## 🔄 Conversation Loop

### Main Loop Structure (main.py):

```
START
  │
  ├─ Initialize memory
  ├─ Print header
  │
  ▼
LOOP:
  ├─ Prompt user for input
  ├─ Receive input string
  │
  ├─ IF input == "memory"
  │    └─ Show all memory
  │        └─ Continue loop
  │
  ├─ IF input == "clear"
  │    └─ Reset memory
  │        └─ Continue loop
  │
  ├─ IF input == "exit/quit"
  │    └─ Exit program
  │
  ├─ ELSE (regular query)
  │    ├─ Call agent.ask(input)
  │    ├─ Display response
  │    ▼
  │    [Full MAS pipeline runs]
  │    │
  │    └─ Display response
  │
  ├─ Handle errors gracefully
  │
  └─ Back to LOOP

EXIT
```

---

## 🛠️ Configuration System

### Settings in agent.py:

```python
# Base URL for Ollama server
OLLAMA_BASE_URL = "http://localhost:11434"

# Model to use
MODEL = "neural-chat:7b"

# Other parameters (in Ollama request):
temperature = 0.7      # Creativity (0.0-1.0)
stream = False         # Non-streaming response
timeout = 60           # Request timeout in seconds
```

### Customization Points:

1. **Model Selection**
   - Change `MODEL` variable
   - Available: `ollama list`

2. **Server Location**
   - Change `OLLAMA_BASE_URL`
   - Run on remote server if needed

3. **Prompt Template**
   - Edit in `ask()` function
   - Change instructions/formatting

4. **Initial Memory**
   - Edit `initialize_memory()` function
   - Add your own facts

5. **Search Strategy**
   - Modify `search_facts()` and `search_conversations()`
   - Implement fuzzy matching, embeddings, etc.

---

## 🧪 Testing Strategy

### Test Modules:

**test_memory.py:**
1. ✅ Memory operations (add facts, add conversations)
2. ✅ Display all stored memory
3. ✅ Fact retrieval with various queries
4. ✅ Conversation retrieval
5. ✅ Context builder functions

**Tests Performed:**
```
TEST 1: Basic Memory Operations
        - Add 4 facts
        - Add 3 conversations
        - Verify counts

TEST 2: Display All Storage
        - List all facts
        - List all conversations

TEST 3: Fact Retrieval
        - Query: "What is my name?"
        - Query: "Tell me about Python"
        - Query: "When is the deadline?"
        - Query: "What am I learning?"

TEST 4: Conversation Retrieval
        - Query: "Do you like Python?"
        - Query: "What's my name?"
        - Query: "When is the deadline?"

TEST 5: Context Building
        - Build facts context
        - Build conversations context
```

---

## 🔐 Security Considerations

### Current Implementation:

1. **Local Only** - No internet required, no data sent to cloud
2. **No Authentication** - Single-user local system
3. **In-Memory Storage** - Cleared on restart
4. **No Sensitive Inputs** - No password handling

### For Production Deployment:

1. **Persistent Storage** - Use database (SQLite, PostgreSQL)
2. **User Auth** - Add login system
3. **Rate Limiting** - Prevent API abuse
4. **Input Sanitization** - Validate user inputs
5. **Error Handling** - Don't expose system details
6. **Audit Logging** - Track all interactions

---

## 🚀 Performance Characteristics

### First Response Time:
- **Model Loading:** 5-30 seconds (one time)
- **Subsequent Requests:** 2-10 seconds typical

### Memory Usage:
- **Model in RAM:** ~4-5 GB for 7B parameters
- **MAS Application:** ~50 MB
- **Typical Memory Store:** <1 MB (even with 1000+ facts)

### Response Quality:
- **Accuracy:** Uses preloaded facts reliably
- **Creativity:** Adjustable via temperature parameter
- **Context Usage:** Good at incorporating provided facts

### Scaling Limits:
- **Memory Size:** Can scale to 100,000+ facts
- **Response Time:** Increases with more memory to search
- **Recommendation:** Consider semantic search at scale

---

## 🔮 Future Enhancements

### Semantic Search:
```
Current: Keyword-based (fast, exact matching)
Future:  Embedding-based (semantic similarity)

Implementation:
  - Generate embeddings for facts
  - Use cosine similarity for retrieval
  - Find conceptually related facts
```

### Conversation Summarization:
```
Current: Store all conversations
Future:  Summarize old conversations

Benefits:
  - Reduce memory usage
  - Faster search
  - Preserve key information
```

### Multi-Agent System:
```
Current: Single agent, single LLM
Future:  Multiple specialized agents

Architecture:
  - Classifier agent (route queries)
  - Memory agent (manage storage)
  - Response agent (generate answers)
  - Learning agent (update knowledge)
```

### Multi-Turn Context:
```
Current: Context built from full history
Future:  Adaptive context windowing

Strategy:
  - Keep recent conversations full
  - Summarize older conversations
  - Implement context compression
```

---

## 📚 Code Structure

### File Dependencies:

```
main.py
├─ agent.py
│  ├─ memory_store.py
│  └─ retriever.py
│     └─ memory_store.py
└─ retriever.py
   └─ memory_store.py

test_memory.py
├─ memory_store.py
└─ retriever.py
   └─ memory_store.py
```

### Classes & Functions:

```
memory_store.py:
  class MemoryStore:
    __init__()
    add_fact(fact)
    add_conversation(user, assistant)
    get_facts()
    get_conversations()
    search_facts(query)
    search_conversations(query)

retriever.py:
  class Retriever:
    __init__(memory_store)
    retrieve_facts(query)
    retrieve_conversations(query)
    build_facts_context(facts)
    build_conversations_context(conversations)

agent.py:
  memory: MemoryStore
  retriever: Retriever
  initialize_memory()
  ask(query)

main.py:
  print_header()
  show_all_memory()
  clear_memory()
  main()
```

---

## 🎓 Learning Outcomes

By studying this architecture, you'll understand:

1. ✅ How memory systems work
2. ✅ Query retrieval algorithms
3. ✅ Prompt engineering for LLMs
4. ✅ API integration patterns
5. ✅ Conversation management
6. ✅ Local AI deployment
7. ✅ Interactive system design
8. ✅ Modular software architecture

---

## 📖 References

### Ollama Documentation
- https://github.com/ollama/ollama

### Neural-Chat Model
- https://huggingface.co/Intel/neural-chat-7b-v1-1

### Prompt Engineering
- OpenAI Prompt Engineering Guide
- Anthropic Constitutional AI

### Local LLMs
- Ollama
- LLaMA
- Mistral
- Neural-Chat

---

**End of Architecture Documentation**
