"""Configuración central del proyecto: rutas, modelos y parámetros del RAG."""

from pathlib import Path

# Rutas
RAIZ = Path(__file__).resolve().parent.parent
CARPETA_DOCUMENTOS = RAIZ / "documentos"
CARPETA_CHROMA = RAIZ / "chroma_db"

# Modelos (todo local: sin API keys)
MODELO_EMBEDDINGS = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
MODELO_LLM = "llama3.2"

# Parámetros del RAG
CHUNK_SIZE = 1000      # caracteres máximos por fragmento
CHUNK_OVERLAP = 200    # solapamiento entre fragmentos para no cortar ideas
K_FRAGMENTOS = 3       # fragmentos recuperados por pregunta
TEMPERATURE = 0        # respuestas fieles al contexto, sin creatividad

USER_AGENT = "local-rag-chat/1.0"
