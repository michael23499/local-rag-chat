"""Chat con tus documentos desde la terminal.

Uso:
    python cli.py        # bucle interactivo; escribe "salir" para terminar
"""

import sys

from rag import config, query

# La consola de Windows usa cp1252 por defecto y los emojis romperían los print
sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def imprimir_fuentes(docs):
    print("\n📚 Fuentes:")
    vistas = set()
    for d in docs:
        clave = (d.metadata.get("source", "?"), d.metadata.get("page"))
        if clave in vistas:
            continue
        vistas.add(clave)
        fuente, pagina = clave
        linea = f"   - {fuente}"
        if pagina is not None:
            linea += f" (página {pagina})"
        print(linea)


def main():
    try:
        vectorstore = query.cargar_vectorstore()
    except query.BibliotecaVacia as error:
        sys.exit(f"❌ {error}")
    llm = query.crear_llm()

    print("💬 Chat con tus documentos (escribe 'salir' para terminar)")
    while True:
        try:
            pregunta = input("\n❓ Pregunta: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not pregunta or pregunta.lower() in {"salir", "exit", "quit"}:
            break

        try:
            respuesta, docs = query.responder(pregunta, vectorstore, llm)
        except Exception as error:  # típico: Ollama no está corriendo
            sys.exit(
                f"❌ No se pudo generar la respuesta: {error}\n"
                f"   ¿Está Ollama corriendo con el modelo '{config.MODELO_LLM}'? "
                f"Prueba: ollama serve  +  ollama pull {config.MODELO_LLM}"
            )

        print(f"\n💬 {respuesta}")
        imprimir_fuentes(docs)


if __name__ == "__main__":
    main()
