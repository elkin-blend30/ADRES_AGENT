"""
pdf_service.py — Extracción de páginas desde PDF.
Maneja archivos de cualquier tamaño sin trabarse.
"""

from pypdf import PdfReader
import io


def extract_pages(file) -> tuple[PdfReader, list[dict]]:
    """
    Args:
        file: UploadedFile de Streamlit o path string

    Returns:
        (reader, pages)
        - reader : PdfReader — usado por export_service para copiar páginas
        - pages  : [{"page_number": int, "text": str}, ...]
    """
    if hasattr(file, "read"):
        # Streamlit sube el archivo en memoria — leer todo de una vez
        content = file.read()
        pdf_bytes = io.BytesIO(content)
    else:
        # Path en disco
        with open(file, "rb") as f:
            content = f.read()
        pdf_bytes = io.BytesIO(content)

    # strict=False tolera PDFs malformados o con errores internos
    reader = PdfReader(pdf_bytes, strict=False)

    pages = []
    for i, page in enumerate(reader.pages):
        try:
            text = page.extract_text() or ""
        except Exception:
            # Si una página no se puede leer, continúa con texto vacío
            text = ""

        pages.append({
            "page_number": i + 1,
            "text": text.strip(),
        })

    return reader, pages