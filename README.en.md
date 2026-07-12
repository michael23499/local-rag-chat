# 🦙 Local RAG Chat — chat with your documents

[Español](README.md) | **English**

![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1.x-1C3C3C)
![Chroma](https://img.shields.io/badge/Chroma-vector%20store-FF6B6B)
![Ollama](https://img.shields.io/badge/Ollama-llama3.2-000000)
![License](https://img.shields.io/badge/License-MIT-green)

A **100% local and free** RAG (Retrieval-Augmented Generation): index your PDFs and web pages, ask questions in natural language and get answers **with citations to the exact source**. No API keys, no cost, and your documents never leave your machine.

![App demo](docs/captura-app.png)

## ✨ Features

- Indexes **PDFs** and **web pages** — including SPAs that render their content with JavaScript (via Playwright).
- Answers **citing the source** (document and page) and shows the exact chunks that backed the answer.
- Everything runs **locally**: HuggingFace embeddings, Chroma vector store and Ollama generation.
- Two interfaces: **web** (Streamlit) and **terminal** (CLI).
- Anti-hallucination: `temperature 0` + an explicit instruction to admit "I don't have that information" when the answer is not in the corpus.

## 🧱 Architecture

```mermaid
flowchart LR
    subgraph Indexing ["🔨 Indexing (once) — python -m rag.ingest"]
        A["📄 PDFs<br/>documentos/"] --> C["✂️ Chunking<br/>1000 chars · overlap 200"]
        B["🌐 Webs<br/>--web URL (--js)"] --> C
        C --> D["🧠 Local embeddings<br/>multilingual MiniLM"]
        D --> E[("📚 Chroma<br/>chroma_db/")]
    end
    subgraph Query ["💬 Query (each question)"]
        F["❓ Question"] --> G["🔎 Top-k retrieval"]
        E --> G
        G --> H["📝 Prompt with context"]
        H --> I["🦙 Ollama · llama3.2"]
        I --> J["✅ Answer + cited sources"]
    end
```

## 🧩 Stack and decisions

| Piece | Choice | Why |
|-------|--------|-----|
| Framework | **LangChain** (Python) | orchestrates loaders, splitter, vector store and LLM |
| Embeddings | **`paraphrase-multilingual-MiniLM-L12-v2`** (local) | free, no API key, multilingual (es/en) |
| Vector store | **Chroma** (persisted on disk) | simple, serverless, ideal for small corpora |
| Generation | **Ollama** (`llama3.2`) | 100% local and free; corpus privacy guaranteed |
| UI | **Streamlit** | web interface in pure Python |
| SPA scraping | **Playwright** | JavaScript-rendered sites expose no content to a simple loader |

## 🚀 Getting started

Requirements: **Python 3.12+** and [Ollama](https://ollama.com) installed.

```bash
git clone https://github.com/michael23499/local-rag-chat.git
cd local-rag-chat
python -m venv .venv
.venv\Scripts\activate        # Windows   (Linux/Mac: source .venv/bin/activate)
pip install -r requirements.txt
ollama pull llama3.2
```

Optional, only if you plan to index JavaScript-rendered sites (SPAs):

```bash
playwright install chromium
```

## 📖 Usage

**1. Add your documents** — copy your PDFs into the `documentos/` folder.

**2. Index the corpus:**

```bash
python -m rag.ingest                                   # PDFs only
python -m rag.ingest --web https://your-site.com          # PDFs + web page
python -m rag.ingest --web https://your-spa.com --js      # JavaScript-rendered site (SPA)
```

**3. Ask:**

```bash
streamlit run app.py     # web UI at http://localhost:8501
python cli.py            # or from the terminal
```

> **Real-world example:** I use it with my CV (PDF) + [my portfolio](https://michael-arismendi-portfolio.vercel.app/) (a React SPA, hence `--js`) as an "ask my CV" assistant.

## 🔍 How it works (RAG in 30 seconds)

An LLM has never read your documents: ask it about them and it will make things up. A RAG solves this in two phases:

1. **Indexing (once):** documents are split into chunks, each chunk is turned into a vector that captures its meaning (embedding) and stored in a vector database.
2. **Query (each question):** the chunks most similar to the question are retrieved, passed to the model with the instruction *"answer using ONLY this"*, and the sources used are shown (citations).

## 🗺️ Limitations and roadmap

- Ollama must be running locally — a design decision (privacy and zero cost), not an oversight.
- Retrieval is pure similarity search (no re-ranking or MMR); enough for small corpora.

Next steps:

- [ ] Token-by-token response streaming
- [ ] Multi-turn conversation history
- [ ] Document upload from the UI itself
- [ ] Automatic answer-quality evaluation (RAGAS)

## 📔 Project history

This project started as an exercise to learn RAG from scratch. The full learning journal — decisions, stumbles and lessons (in Spanish) — lives in [docs/APRENDIZAJE.md](docs/APRENDIZAJE.md); it was later refactored into the current structure.

## 📄 License

[MIT](LICENSE) — [Michael Arismendi](https://michael-arismendi-portfolio.vercel.app/)
