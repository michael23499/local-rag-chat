# 🦙 Local RAG Chat — chatea con tus documentos

**Español** | [English](README.en.md)

![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1.x-1C3C3C)
![Chroma](https://img.shields.io/badge/Chroma-vector%20store-FF6B6B)
![Ollama](https://img.shields.io/badge/Ollama-llama3.2-000000)
![License](https://img.shields.io/badge/License-MIT-green)

RAG (Retrieval-Augmented Generation) **100% local y gratis**: indexa tus PDFs y páginas web, pregúntales en lenguaje natural y obtén respuestas **con citas a la fuente exacta**. Sin API keys, sin coste, sin que tus documentos salgan de tu máquina.

![Demo de la app](docs/captura-app.png)

## ✨ Qué hace

- Indexa **PDFs** y **páginas web** — incluidas SPAs que cargan su contenido con JavaScript (vía Playwright).
- Responde **citando la fuente** (documento y página) y muestra los fragmentos exactos que justificaron la respuesta.
- Todo corre **en local**: embeddings de HuggingFace, base vectorial Chroma y generación con Ollama.
- Dos interfaces: **web** (Streamlit) y **terminal** (CLI).
- Anti-alucinación: `temperature 0` + instrucción explícita de admitir "no tengo ese dato" cuando la respuesta no está en el corpus.

## 🧱 Arquitectura

```mermaid
flowchart LR
    subgraph Indexación ["🔨 Indexación (una vez) — python -m rag.ingest"]
        A["📄 PDFs<br/>documentos/"] --> C["✂️ Chunking<br/>1000 chars · overlap 200"]
        B["🌐 Webs<br/>--web URL (--js)"] --> C
        C --> D["🧠 Embeddings locales<br/>MiniLM multilingüe"]
        D --> E[("📚 Chroma<br/>chroma_db/")]
    end
    subgraph Consulta ["💬 Consulta (cada pregunta)"]
        F["❓ Pregunta"] --> G["🔎 Retrieval top-k"]
        E --> G
        G --> H["📝 Prompt con contexto"]
        H --> I["🦙 Ollama · llama3.2"]
        I --> J["✅ Respuesta + fuentes citadas"]
    end
```

## 🧩 Stack y decisiones

| Pieza | Elección | Por qué |
|-------|----------|---------|
| Framework | **LangChain** (Python) | orquesta loaders, splitter, vector store y LLM |
| Embeddings | **`paraphrase-multilingual-MiniLM-L12-v2`** (local) | gratis, sin API key, multilingüe (es/en) |
| Vector store | **Chroma** (persistente en disco) | simple, sin servidor, ideal para corpus pequeños |
| Generación | **Ollama** (`llama3.2`) | 100% local y gratis; la privacidad del corpus está garantizada |
| UI | **Streamlit** | interfaz web en puro Python |
| Scraping de SPAs | **Playwright** | las webs con JavaScript no exponen su contenido a un loader simple |

## 🚀 Puesta en marcha

Requisitos: **Python 3.12+** y [Ollama](https://ollama.com) instalado.

```bash
git clone https://github.com/michael23499/local-rag-chat.git
cd local-rag-chat
python -m venv .venv
.venv\Scripts\activate        # Windows   (Linux/Mac: source .venv/bin/activate)
pip install -r requirements.txt
ollama pull llama3.2
```

Opcional, solo si vas a indexar webs con JavaScript (SPAs):

```bash
playwright install chromium
```

## 📖 Uso

**1. Añade tus documentos** — copia tus PDFs a la carpeta `documentos/`.

**2. Indexa el corpus:**

```bash
python -m rag.ingest                                   # solo PDFs
python -m rag.ingest --web https://tu-web.com          # PDFs + página web
python -m rag.ingest --web https://tu-spa.com --js     # web con JavaScript (SPA)
```

**3. Pregunta:**

```bash
streamlit run app.py     # interfaz web en http://localhost:8501
python cli.py            # o desde la terminal
```

> **Ejemplo real:** yo lo uso con mi CV (PDF) + [mi portfolio](https://michael-arismendi-portfolio.vercel.app/) (SPA en React, por eso `--js`) como un "pregúntale a mi CV".

## 🔍 Cómo funciona (RAG en 30 segundos)

Un LLM no ha leído tus documentos: si le preguntas por ellos, se lo inventa. Un RAG lo resuelve en dos fases:

1. **Indexación (una vez):** los documentos se trocean en fragmentos, cada fragmento se convierte en un vector que captura su significado (embedding) y se guarda en una base vectorial.
2. **Consulta (cada pregunta):** se buscan los fragmentos más parecidos a la pregunta (retrieval), se le pasan al modelo con la instrucción *"responde usando SOLO esto"* y se muestran las fuentes usadas (citas).

## 🗺️ Limitaciones y roadmap

- Ollama debe estar corriendo en local — es una decisión de diseño (privacidad y coste cero), no un descuido.
- El retrieval es por similitud pura (sin re-ranking ni MMR); suficiente para corpus pequeños.

Próximos pasos:

- [ ] Streaming de la respuesta token a token
- [ ] Historial de conversación multivuelta
- [ ] Subida de documentos desde la propia interfaz
- [ ] Evaluación automática de la calidad de las respuestas (RAGAS)

## 📔 Historia del proyecto

Este proyecto nació como ejercicio para aprender RAG desde cero. El diario completo del proceso — decisiones, tropiezos y lecciones — está en [docs/APRENDIZAJE.md](docs/APRENDIZAJE.md); después lo refactoricé a la estructura actual.

## 📄 Licencia

[MIT](LICENSE) — [Michael Arismendi](https://michael-arismendi-portfolio.vercel.app/)
