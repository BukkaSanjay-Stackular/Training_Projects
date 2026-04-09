## Corrective RAG (Stackular website chatbot)

This repo is a small **RAG chatbot MVP** for Stackular:

- **Vector DB**: Pinecone
- **Embeddings**: `BAAI/bge-base-en-v1.5` (dimension **768**)
- **LLM**: Google Gemini (LangChain)
- **Optional fallback**: Tavily web search
- **UI for testing**: Streamlit (`streamlit_app.py`)

### 1) Setup

Create a virtual env and install deps (using `uv`):

```bash
uv sync
```

Copy `.env.example` → `.env` and fill in:

- `GOOGLE_API_KEY`
- `PINECONE_API_KEY`, `PINECONE_INDEX_NAME`, `PINECONE_CLOUD`, `PINECONE_REGION`
- `TAVILY_API_KEY` (optional, only used if web search runs)
- `LANGSMITH_API_KEY` (optional)

If you enable JS-rendered crawling, install Playwright browsers:

```bash
playwright install
```

### 2) Ingest data into Pinecone

Option A: from Streamlit sidebar (easy)

- Run Streamlit
- Click **Run ingestion**

Option B: CLI

```bash
python ingest_cli.py
```

Optional:

```bash
python ingest_cli.py --pdf-dir "C:\path\to\pdfs" --internal-dir "C:\path\to\internal_docs"
```

### 3) Run the Streamlit chatbot

```bash
streamlit run streamlit_app.py
```

### Notes

- This bot is designed to answer **using retrieved context** and show **sources**.
- If the bot can’t find relevant internal chunks, it can optionally run **Tavily** and then answer.
- Do **not** commit `.env` (it contains secrets). Rotate keys if they were ever shared publicly.
