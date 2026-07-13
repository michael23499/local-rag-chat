"""Indexación del corpus: carga PDFs y webs, trocea y construye la base vectorial.

Uso:
    python -m rag.ingest                          # indexa los PDFs de documentos/
    python -m rag.ingest --web URL [URL ...]      # añade páginas web al corpus
    python -m rag.ingest --web URL --js           # renderiza la web con Playwright (SPAs)
"""

import argparse
import shutil
import sys

import requests
from bs4 import BeautifulSoup
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

from rag import config

# La consola de Windows usa cp1252 por defecto y los emojis romperían los print
sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def cargar_pdfs():
    """Carga todos los PDFs de la carpeta de documentos (un Document por página)."""
    documentos = []
    for pdf in sorted(config.CARPETA_DOCUMENTOS.glob("*.pdf")):
        for num_pagina, pagina in enumerate(PdfReader(pdf).pages):
            texto = pagina.extract_text() or ""
            if texto.strip():
                documentos.append(
                    Document(
                        page_content=texto,
                        metadata={"source": pdf.name, "page": num_pagina},
                    )
                )
        print(f"  📄 {pdf.name}")
    return documentos


def cargar_web_simple(url):
    """Descarga el HTML servido y extrae su texto (suficiente para webs estáticas)."""
    respuesta = requests.get(url, headers={"User-Agent": config.USER_AGENT}, timeout=30)
    respuesta.raise_for_status()
    texto = BeautifulSoup(respuesta.text, "html.parser").get_text(separator="\n", strip=True)
    return Document(page_content=texto, metadata={"source": url})


def cargar_web_js(url):
    """Renderiza la web en un Chromium headless (Playwright) y extrae el texto final.

    Necesario para SPAs: su HTML servido es un cascarón vacío hasta que corre el JS.
    Se usa innerText del navegador (no el HTML crudo): respeta el layout visual,
    así los textos de elementos adyacentes no quedan pegados sin separador.
    Requiere haber ejecutado antes: playwright install chromium
    """
    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        navegador = pw.chromium.launch()
        pagina = navegador.new_page(user_agent=config.USER_AGENT)
        pagina.goto(url, wait_until="networkidle")
        # Los menús de navegación solo meten ruido en el corpus
        pagina.evaluate("document.querySelectorAll('nav').forEach((n) => n.remove())")
        # innerText omite las secciones con content-visibility:auto que estén
        # fuera del viewport (optimización común en SPAs): forzar su renderizado
        # para capturar la página completa.
        pagina.evaluate(
            "document.querySelectorAll('*').forEach((el) => {"
            "  if (getComputedStyle(el).contentVisibility === 'auto')"
            "    el.style.contentVisibility = 'visible';"
            "})"
        )
        texto = pagina.inner_text("body")
        navegador.close()
    return Document(page_content=texto, metadata={"source": url})


def cargar_webs(urls, renderizar_js=False):
    """Carga páginas web. Con renderizar_js usa Playwright (necesario para SPAs)."""
    documentos = []
    for url in urls:
        doc = cargar_web_js(url) if renderizar_js else cargar_web_simple(url)
        print(f"  🌐 {url} ({len(doc.page_content)} caracteres)")
        documentos.append(doc)
    return documentos


def indexar(fragmentos, embeddings):
    """Reconstruye la base vectorial desde cero para evitar fragmentos duplicados."""
    if config.CARPETA_CHROMA.exists():
        shutil.rmtree(config.CARPETA_CHROMA)
    Chroma.from_documents(
        documents=fragmentos,
        embedding=embeddings,
        persist_directory=str(config.CARPETA_CHROMA),
    )


def main():
    parser = argparse.ArgumentParser(
        description="Indexa PDFs (y webs opcionales) en la base vectorial local."
    )
    parser.add_argument("--web", nargs="+", default=[], metavar="URL",
                        help="URLs a añadir al corpus")
    parser.add_argument("--js", action="store_true",
                        help="renderiza las webs con Playwright (para SPAs)")
    args = parser.parse_args()

    print("📚 Cargando corpus...")
    documentos = cargar_pdfs()
    documentos += cargar_webs(args.web, renderizar_js=args.js)
    if not documentos:
        sys.exit(
            f"No hay nada que indexar: pon algún PDF en {config.CARPETA_DOCUMENTOS} "
            "o pasa una URL con --web."
        )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE, chunk_overlap=config.CHUNK_OVERLAP
    )
    fragmentos = splitter.split_documents(documentos)
    print(f"✂️  {len(documentos)} documentos → {len(fragmentos)} fragmentos")

    print("🧠 Generando embeddings e indexando (la primera vez descarga el modelo)...")
    embeddings = HuggingFaceEmbeddings(model_name=config.MODELO_EMBEDDINGS)
    indexar(fragmentos, embeddings)
    print(f"✅ Base vectorial creada en {config.CARPETA_CHROMA}")


if __name__ == "__main__":
    main()
