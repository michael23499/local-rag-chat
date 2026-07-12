"""Consulta del RAG: retrieval en Chroma + generación con Ollama, citando fuentes."""

from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_ollama import ChatOllama

from rag import config

PROMPT = """Eres un asistente que responde preguntas sobre los documentos del usuario
basándote únicamente en la INFORMACIÓN de abajo.

Reglas:
- Responde de forma directa y natural, sin frases como "según el contexto" o "según los documentos".
- Si la respuesta no está en la información, di simplemente: "No tengo ese dato en los documentos".
- Responde en español.

INFORMACIÓN:
{contexto}

PREGUNTA: {pregunta}

RESPUESTA:"""


class BibliotecaVacia(RuntimeError):
    """La base vectorial no existe todavía: hay que ejecutar la indexación."""


def cargar_vectorstore():
    """Abre la base vectorial existente; falla claro si aún no se ha indexado."""
    if not config.CARPETA_CHROMA.exists():
        raise BibliotecaVacia(
            f"No existe la base vectorial en {config.CARPETA_CHROMA}. "
            "Ejecuta primero: python -m rag.ingest"
        )
    embeddings = HuggingFaceEmbeddings(model_name=config.MODELO_EMBEDDINGS)
    return Chroma(
        persist_directory=str(config.CARPETA_CHROMA), embedding_function=embeddings
    )


def crear_llm():
    return ChatOllama(model=config.MODELO_LLM, temperature=config.TEMPERATURE)


def responder(pregunta, vectorstore, llm):
    """Ciclo RAG completo: retrieval → prompt con contexto → generación.

    Devuelve la respuesta y los fragmentos usados (para citar las fuentes).
    """
    docs = vectorstore.similarity_search(pregunta, k=config.K_FRAGMENTOS)
    contexto = "\n\n".join(d.page_content for d in docs)
    respuesta = llm.invoke(PROMPT.format(contexto=contexto, pregunta=pregunta))
    return respuesta.content, docs
