"""Interfaz web del RAG con Streamlit.

Se ejecuta con:
    streamlit run app.py
"""

import streamlit as st

from rag import config, query

st.set_page_config(page_title="Chatea con tus documentos", page_icon="🦙")
st.title("🦙 Chatea con tus documentos")
st.caption(
    "RAG 100% local (Ollama + Chroma): responde solo con tus documentos y cita la fuente"
)


@st.cache_resource
def cargar_rag():
    """Carga los modelos una sola vez, no en cada pregunta."""
    return query.cargar_vectorstore(), query.crear_llm()


try:
    vectorstore, llm = cargar_rag()
except query.BibliotecaVacia:
    st.error("Todavía no hay documentos indexados. Ejecuta primero: `python -m rag.ingest`")
    st.stop()

pregunta = st.text_input("❓ Escribe tu pregunta:")

if pregunta:
    with st.spinner("🤔 Pensando..."):
        try:
            respuesta, docs = query.responder(pregunta, vectorstore, llm)
        except Exception as error:  # típico: Ollama no está corriendo
            st.error(
                f"No se pudo generar la respuesta: {error}\n\n"
                f"¿Está Ollama corriendo con el modelo `{config.MODELO_LLM}`? "
                f"Prueba `ollama serve` y `ollama pull {config.MODELO_LLM}`."
            )
            st.stop()

    st.subheader("💬 Respuesta")
    st.write(respuesta)

    # Cada fragmento recuperado se muestra como desplegable: al abrirlo se ve
    # el texto exacto que justificó la respuesta.
    st.subheader("📚 Fuentes (los fragmentos usados)")
    for i, d in enumerate(docs, start=1):
        fuente = d.metadata.get("source", "?")
        pagina = d.metadata.get("page")
        titulo = f"📄 Fragmento {i} — {fuente}"
        if pagina is not None:
            titulo += f" (página {pagina})"
        with st.expander(titulo):
            st.write(d.page_content)
