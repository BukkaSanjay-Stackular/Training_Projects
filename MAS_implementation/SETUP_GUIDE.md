# 🚀 MAS Setup & Run Guide

**Complete step-by-step instructions to get your Memory-Augmented System running!**

---

## 📋 Prerequisites Check

Before starting, verify you have:

- **Python 3.8+** installed
- **Ollama** application installed  
- **Internet connection** to download the model
- **~5 GB free space** (for the neural-chat:7b model)

---

## ⚙️ STEP 1: Install Ollama

### For Windows:
1. Go to https://ollama.ai
2. Click "Download for Windows"
3. Run the installer
4. Follow the installation prompts
5. Restart your computer

### For macOS:
```bash
# Or download from https://ollama.ai
brew install ollama
```

### For Linux:
```bash
curl https://ollama.ai/install.sh | sh
```

---

## 📥 STEP 2: Download the Model

Open PowerShell (Windows) or Terminal (Mac/Linux) and run:

```bash
ollama pull neural-chat:7b
```

**This will download ~4.5 GB and may take 5-15 minutes.**

Once complete, you should see:
```
pulling 7c4ad5 100% ████████████████ 4.1 GB
verifying sha256 digest
writing manifest
success
```

---

## 🎯 STEP 3: Start the Ollama Server

Keep a terminal open and run:

```bash
ollama serve
```

**You should see:**
```
time=... level=INFO msg="Listening on 127.0.0.1:11434"
```

⚠️ **Keep this terminal running!** It's the LLM server.

---

## 💻 STEP 4: Open a New Terminal for MAS

Open a **new PowerShell / Terminal window** (keep Ollama running in the first one):

```bash
cd c:\Users\Lenovo\Documents\MAS_implementation
```

---

## 🧪 STEP 5: Run Tests (Optional but Recommended)

Verify everything is set up correctly:

```bash
python test_memory.py
```

**Expected:** You should see all tests pass with checkmarks ✓

---

## 🚀 STEP 6: Launch the MAS!

Run the main system:

```bash
python main.py
```

**You should see:**
```
============================================================
🧠 MEMORY-AUGMENTED SYSTEM (MAS)
   Powered by Ollama (Local LLM)
============================================================

📡 Configuration:
   Model: neural-chat:7b
   Ollama URL: http://localhost:11434

💡 Usage:
   • Type your question and press Enter
   • Type 'memory' to see all stored memory
   • Type 'clear' to reset memory
   • Type 'exit' or 'quit' to stop

============================================================

⏳ Loading initial memory...

📚 INITIALIZING MEMORY STORE...
```

---

## 🗣️ STEP 7: Try It Out!

Type your first question:

```
🗣️  You: What is my name?
```

### What Happens Next:

1. **System retrieves memory** → Shows matching facts
2. **Builds context** → Formats everything for the LLM
3. **Creates prompt** → Shows exactly what it sends to the model
4. **Calls Ollama** → Waits for the model to respond
5. **Updates memory** → Saves your Q&A for later
6. **Shows response** → Displays the answer

You'll see all these steps with `===` section headers!

---

## 📚 Example Queries to Try

### Test 1: Name Recognition
```
🗣️  You: What is my name?
```
Should respond: "Your name is Sanjay" (remembers from preloaded facts)

### Test 2: Preference Memory
```
🗣️  You: What do I like?
```
Should respond: "You like Python" (from preloaded facts)

### Test 3: Learning History
```
🗣️  You: What am I learning?
```
Should respond: "You are learning AI and Machine Learning"

### Test 4: General Question
```
🗣️  You: Tell me a joke about Python
```
System will use memory + ask the LLM for context

### Test 5: Conversation Building
```
🗣️  You: Did we talk about Python before?
```
System will find past conversations mentioning Python

---

## 🎮 Special Commands

### View All Memory
```
🗣️  You: memory
```
Displays all stored facts and conversations.

### Reset Memory
```
🗣️  You: clear
```
Clears everything and reloads initial facts.

### Exit
```
🗣️  You: exit
```
or `quit` or `q` or Ctrl+C

---

## 🔍 Understanding the Output

When you ask a question, you'll see:

### 1. RETRIEVED FACTS
Facts the system found relevant to your query:
```
=== RETRIEVED FACTS ===
  ✓ User name is Sanjay
  ✓ User likes Python
```

### 2. RETRIEVED CONVERSATIONS
Past conversations matching your query:
```
=== RETRIEVED CONVERSATIONS ===
  Q: I love Python
  A: That's great!
```

### 3. PROMPT SENT TO MODEL
The exact prompt the system creates:
```
=== PROMPT SENT TO MODEL ===
You are a helpful AI assistant with access to user information...
Use the following context...
Question: What is my name?
```

### 4. MODEL RESPONSE
The answer from neural-chat:7b:
```
=== MODEL RESPONSE ===
Your name is Sanjay. Python is a great language for AI!
```

---

## ❌ Troubleshooting

### Problem: "Cannot connect to Ollama"

**Solution:**
```bash
# Check Ollama is running
curl http://localhost:11434/api/tags

# If error, restart Ollama in other terminal:
ollama serve
```

### Problem: Model not found / "Model failed to load"

**Solution:**
```bash
# Check model is installed
ollama list

# If not there, pull it:
ollama pull neural-chat:7b

# Wait for download to complete!
```

### Problem: Very slow responses

**Solution:**
- First response takes 10-30 seconds (model loading)
- Subsequent responses are faster
- Check your CPU usage (Ollama uses CPU by default)
- Make sure no other heavy apps are running

### Problem: "ModuleNotFoundError: No module named 'requests'"

**Solution:**
```bash
pip install requests
```

### Problem: Port 11434 already in use

**Solution:**
```bash
# Kill existing Ollama process
taskkill /IM ollama.exe

# Or specify different port in agent.py:
# Change: OLLAMA_BASE_URL = "http://localhost:11434"
# To:     OLLAMA_BASE_URL = "http://localhost:11435"
```

---

## 📊 File Overview

| File | Purpose |
|------|---------|
| `agent.py` | Core MAS logic (retrieval → prompt → LLM → response) |
| `memory_store.py` | Stores facts and conversations, provides search |
| `retriever.py` | Retrieves relevant memory for context building |
| `main.py` | Interactive CLI interface |
| `test_memory.py` | Tests all components work correctly |
| `README.md` | Full project documentation |

---

## 🎓 What's Happening Behind the Scenes?

### The Memory-Augmented System Flow:

```
User Types Query
    ↓
[1] Retriever searches memory for matching facts & conversations
    ↓
[2] Context Builder formats the retrieved information
    ↓
[3] Prompt Constructor creates a detailed prompt for the LLM
    ↓
[4] Ollama API receives the prompt (HTTP request)
    ↓
[5] neural-chat:7b processes and responds
    ↓
[6] Agent receives response
    ↓
[7] System stores the Q&A in conversation memory
    ↓
System displays response to user
    ↓
Loop back for next question
```

---

## ✅ Success Checklist

- [ ] Ollama installed and running (`ollama serve`)
- [ ] neural-chat:7b model downloaded (`ollama list` shows it)
- [ ] Python 3.8+ installed (`python --version`)
- [ ] requests library installed (`pip install requests`)
- [ ] test_memory.py passes all tests
- [ ] main.py starts without errors
- [ ] "What is my name?" returns "Sanjay"
- [ ] Memory command shows preloaded facts
- [ ] Can ask follow-up questions
- [ ] System stores conversations in memory

---

## 🎯 Next Steps

1. **Explore the code** - Read comments in agent.py to understand the flow
2. **Modify facts** - Edit initialize_memory() to add your own facts
3. **Try different queries** - See how the system handles various contexts
4. **Check memory growth** - Ask "memory" to see how conversations accumulate
5. **Experiment with prompts** - Modify the prompt in agent.py to change behavior

---

## 📞 Getting Help

**If something doesn't work:**

1. Check Troubleshooting section above
2. Verify Ollama is running: `curl http://localhost:11434/api/tags`
3. Run tests: `python test_memory.py`
4. Check the README.md for detailed architecture info
5. Look at the code comments for each function

---

## 🎉 Enjoy Your Memory-Augmented System!

You now have a working AI system that:
- Remembers facts about you
- Learns from conversations
- Retrieves relevant context
- Uses a local LLM for responses
- Shows you exactly what's happening internally

**Happy exploring! 🚀**
