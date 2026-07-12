# 📔 Diario de aprendizaje — Mi primer RAG

> **Nota:** este es el diario histórico de cómo construí el proyecto paso a paso, con sus decisiones, tropiezos y lecciones. Los scripts numerados (`01_...` a `06_...`) que se mencionan aquí se refactorizaron después en el paquete `rag/` — la estructura actual está en el [README](../README.md).

Proyecto para aprender **RAG** (Retrieval-Augmented Generation) desde cero, con **LangChain + Python**.

---

## 🎯 ¿Qué es un RAG? (la idea en pocas líneas)

Un LLM es muy listo, pero **no ha leído mis documentos**. Si le pregunto por
ellos, se lo inventa o no sabe.

Un **RAG** lo resuelve en dos momentos:

1. **Indexación (una vez):** le damos a leer mis documentos y los guardamos en una
   "biblioteca inteligente" (un *vector store*).
2. **Consulta (en cada pregunta):** el sistema busca en esa biblioteca los trozos más
   relevantes y se los pasa al modelo diciéndole *"responde usando SOLO esto"*. Además, me
   dice **de qué documento** sacó la respuesta (las **citas**).

**RAG = Retrieval (recuperar trozos relevantes) + Augmented Generation (generar apoyado en ellos).**

---

## 🧩 Decisiones del proyecto

| Pieza | Elección | Por qué |
|-------|----------|---------|
| Lenguaje | **Python** | LangChain está más maduro en Python; es lo más pedido en ofertas. |
| Framework | **LangChain** | Orquesta todas las piezas de un RAG. |
| Corpus (datos) | **PDFs locales + mi página web** | Documentos que conozco → fácil verificar si responde bien. |
| Embeddings | **Locales** (HuggingFace / sentence-transformers) | Gratis, sin API key. Anthropic NO tiene API de embeddings. |
| Generación | **Ollama** (`llama3.2`) | El plan inicial era Claude Haiku (API de pago); en el Paso 8 cambié a Ollama para que todo fuera 100% local y gratis. |
| Vector store | **Chroma** (local) | Sencillo, se guarda en disco, sin servidor. |

---

## 🪜 Pasos dados

### Paso 0 — Comprobar Python
- Verifiqué que tengo **Python 3.12.10** instalado:
  ```powershell
  python --version
  ```

### Paso 1 — Crear el proyecto y el entorno virtual
- Creé la carpeta del proyecto en el Escritorio: `mi-primer-rag`.
- Dentro, creé un **entorno virtual** (una "cajita" aislada donde se instalan las
  librerías solo de este proyecto, sin ensuciar el Python global):
  ```powershell
  python -m venv .venv
  ```
  - `python` → mi Python 3.12.10
  - `-m venv` → ejecuta la herramienta oficial de entornos virtuales
  - `.venv` → carpeta donde se crea (el punto = carpeta "de sistema", no se toca a mano)
- Por dentro, `.venv/` tiene su propio Python y su propio `pip` (instalador de librerías).

### Paso 2 — Ordenar la casa
- Buena práctica: **separar datos del código**. Creé la carpeta `documentos/` y moví ahí
  los PDFs:
  ```powershell
  mkdir documentos
  mv *.pdf documentos/
  ```

---

### Paso 3 — Activar el entorno virtual
- "Activar" el venv le dice a la terminal: *usa el Python y el pip de esta cajita*.
- En PowerShell (Windows):
  ```powershell
  .venv\Scripts\Activate.ps1
  ```
- Cuando está activado, aparece `(.venv)` al principio de la línea.
- ⚠️ Si Windows bloquea el script ("ejecución de scripts deshabilitada"), se arregla una vez con:
  ```powershell
  Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
  ```

### Paso 4 — Instalar las librerías
- Librerías instaladas y para qué sirve cada una:
  | Librería | Para qué |
  |----------|----------|
  | `langchain` | Framework principal: orquesta el RAG |
  | `langchain-community` | Loaders de PDF y web |
  | `langchain-huggingface` + `sentence-transformers` | Embeddings locales (gratis) |
  | `langchain-chroma` + `chromadb` | Base de datos vectorial |
  | `pypdf` | Leer el texto de los PDFs |
  | `beautifulsoup4` | Leer el texto de páginas web |

> ⚠️ **TROPIEZO IMPORTANTE:** el prefijo `!` del chat del asistente de código ejecuta los comandos en un
> shell aparte que **NO hereda el `(.venv)`**. Por eso un `!pip install` instala en otro Python y
> luego falla con `ModuleNotFoundError`. Solución: instalar/ejecutar desde **mi propia ventana de
> PowerShell** (donde veo `(.venv)`), o usando la ruta directa al Python del venv
> (`.venv\Scripts\python.exe -m pip install ...`).

> ⚠️ **OTRO TROPIEZO:** NO actualizar pip con `pip install --upgrade pip` en Windows mientras está
> en uso → lo deja roto (`No module named 'pip'`). Si pasa, se repara con:
> ```powershell
> python -m ensurepip --upgrade
> ```

#### La forma que funcionó: `requirements.txt`
- Mejor práctica: poner todas las librerías en un archivo `requirements.txt` (una por línea) y
  instalarlas de golpe con un comando corto (así no se parte al copiar/pegar):
  ```powershell
  python -m pip install -r requirements.txt
  ```
  - `-r` = *read* (lee la lista del archivo).
- Comprobar lo instalado: `python -m pip list`.
- ⚠️ Al pegar comandos largos de varias líneas en PowerShell, este ejecuta cada línea por
  separado → error. Por eso conviene un comando de una sola línea (o `requirements.txt`).
- Nota: el proyecto usa **LangChain 1.x** (versión moderna, sintaxis modular por paquetes).

### Paso 5 — Cargar los PDFs (script `01_cargar_pdfs.py`)
- Un **document loader** abre un archivo y extrae su texto. Usamos `PyPDFLoader`.
- Cada página se convierte en un objeto **`Document`** con dos partes:
  - `page_content` → el texto.
  - `metadata` → de dónde viene (`source`, `page`, `title`, `author`...).
- 👉 Esos metadatos serán la base de las **citas**.
- Resultado: 2 PDFs → 4 documentos (páginas). Texto extraído correctamente. ✅
- ⚠️ Sale un `DeprecationWarning` de `langchain-community` (se va a descontinuar). No rompe nada
  por ahora; funciona igual.

### Paso 6 — Trocear en fragmentos / *chunking* (script `02_trocear.py`)
- **Chunking** = partir las páginas en trozos pequeños (*chunks*).
- ¿Por qué? (1) la búsqueda es más **precisa** (encuentra el párrafo exacto) y (2) le pasamos al
  modelo **solo lo justo** (ahorra tokens).
- Herramienta: `RecursiveCharacterTextSplitter` (respeta párrafos/frases, no corta a lo bruto).
  - `chunk_size=1000` → máx. 1000 caracteres por trozo.
  - `chunk_overlap=200` → cada trozo repite las últimas 200 letras del anterior, para no cortar
    ideas a la mitad.
- Cada fragmento **HEREDA los metadatos** de su página (`source`, `page`) → seguimos pudiendo citar.
- Resultado: 4 páginas → **18 fragmentos**. ✅

### Paso 7 — Embeddings + vector store (script `03_indexar.py`)  ✅ HECHO
- **Embedding** = convertir un texto en una lista de números (un **vector**) que captura su
  **significado**. Textos parecidos → vectores cercanos (analogía: un mapa donde los textos del
  mismo tema quedan juntos).
- **Vector store** (Chroma) = base de datos que guarda esos vectores y encuentra "los más cercanos"
  rápido. Se guarda en disco (carpeta `chroma_db/`) → solo se calcula una vez.
- Modelo de embeddings: **local y gratis** (`paraphrase-multilingual-MiniLM-L12-v2`), multilingüe
  porque el contenido está en español e inglés.
- `similarity_search(pregunta, k=2)` = el "retrieval": busca los 2 fragmentos más parecidos a la
  pregunta (aún SIN el LLM).

### Paso 8 — RAG completo con citas (script `04_preguntar.py`)  ✅ HECHO 🎉
- Decisión: en vez de Claude (API de pago), usamos **Ollama** = modelos de IA **locales y gratis**,
  sin API key ni internet. Modelo de generación: **`llama3.2`**.
- Librería: `langchain-ollama` (`ChatOllama`).
- Flujo del RAG completo:
  1. Cargar los **mismos** embeddings que al indexar.
  2. Abrir la biblioteca `chroma_db` (sin re-indexar).
  3. Conectar con Ollama (`ChatOllama(model="llama3.2", temperature=0)`).
  4. `similarity_search(pregunta, k=3)` → **retrieval** (3 fragmentos relevantes).
  5. Juntar los fragmentos en un **CONTEXTO**.
  6. Montar un **prompt**: "responde usando SOLO este contexto".
  7. `llm.invoke(prompt)` → **generación**.
  8. Mostrar **respuesta** + **fuentes deduplicadas** (las citas).
- ✅ Probado: respondió correctamente sobre el CV citando las fuentes.
- ⚠️ El `Warning HF_TOKEN` al cargar embeddings es inofensivo (solo límite de descargas de HuggingFace).

---

## 🏆 ¡RAG BÁSICO COMPLETADO!
De cero a un RAG funcional que responde sobre los PDFs con citas, 100% local y gratis.

### Paso 9 — Añadir la página web al corpus
- **9a (script `05_indexar_con_web.py`):** `WebBaseLoader` = loader web simple. PROBLEMA: solo
  extrajo **110 caracteres** de mi portfolio. Razón: la web es una **SPA** (React en Vercel)
  que carga su contenido con **JavaScript**, y `WebBaseLoader` no ejecuta JS (solo ve el cascarón).
- **9b (script `06_indexar_web_js.py`):** SOLUCIÓN con **Playwright** (un navegador "robot" que
  abre la web, espera a que cargue el JS y extrae el texto real).
  - Instalar: `python -m pip install playwright html2text` + `python -m playwright install chromium`.
  - Loader: `AsyncChromiumLoader([url]).load()` (HTML renderizado) +
    `Html2TextTransformer().transform_documents(...)` (HTML → texto limpio).
  - Resultado: **7773 caracteres** extraídos. ✅ Biblioteca reconstruida con PDFs + web (28 fragmentos).
- 💡 Lección: para webs modernas con mucho JavaScript, el loader simple no basta → Playwright.

### Paso 10 — Interfaz web con Streamlit (archivo `app.py`)  ✅ HECHO 🎉
- **Streamlit** convierte un script Python en una página web interactiva (sin saber HTML/CSS/JS).
- Se ejecuta distinto: `python -m streamlit run app.py` (NO `python app.py`). Abre el navegador
  en `http://localhost:8501`. Parar con `Ctrl+C`.
- `@st.cache_resource` carga los modelos (embeddings + Ollama) UNA sola vez, no en cada pregunta.
- Permite preguntar las veces que quieras.
- ✅ Probado: responde y cita las 3 fuentes (los 2 PDFs + la web).
- ⚠️ Ruido de `torchvision` al arrancar: lo suelta el "vigilante de archivos" de Streamlit al
  inspeccionar `transformers`. Inofensivo. Se apaga con `.streamlit/config.toml`:
  ```toml
  [server]
  fileWatcherType = "none"
  ```
  (requiere reiniciar Streamlit para que aplique).

---

## 🏆🏆 PROYECTO COMPLETO
RAG funcional de principio a fin, **100% local y gratis**:
- Corpus: 2 PDFs (CV es/en) + página web (portfolio, cargada con Playwright por ser SPA).
- Embeddings locales (HuggingFace) + Chroma + generación con Ollama (`llama3.2`).
- Responde citando la fuente, con interfaz web propia (Streamlit).

## 🔧 Mejoras aplicadas después
- ✅ **Respuestas naturales:** ajustado el prompt para que NO diga "según el contexto" y responda directo.
- ✅ **Ver el trozo de cada cita:** las fuentes son desplegables (`st.expander`) que muestran el texto exacto usado.
- ✅ **Refactor a paquete `rag/`:** los scripts numerados se consolidaron en módulos reutilizables
  (`config`, `ingest`, `query`) + dos interfaces (`app.py`, `cli.py`). Ver [README](../README.md).
- ✅ **Adiós al `DeprecationWarning`:** `langchain-community` está siendo descontinuada, así que los
  loaders se reimplementaron directamente con `pypdf`, `requests` + `beautifulsoup4` y Playwright.

## 💡 Ideas para más adelante
- Historial de conversación (que recuerde preguntas anteriores).
- Streaming de la respuesta token a token.
- Subir documentos desde la propia interfaz.
- Evaluación automática de calidad de respuestas (RAGAS).
