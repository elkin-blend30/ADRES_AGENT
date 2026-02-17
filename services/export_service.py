"""
export_service.py — Genera PDFs segmentados en memoria.

Dos modos:
  - generate_grouped_pdfs     : un PDF por bloque consecutivo
  - generate_merged_by_type   : un PDF por tipo documental
                                (une todas las páginas del mismo tipo)
"""

from pypdf import PdfReader, PdfWriter
from services.grouping_service import detect_blocks, group_by_type
import io


def generate_grouped_pdfs(reader: PdfReader, grouped: list[list[dict]]) -> list[dict]:
    """
    Genera un PDF por cada bloque consecutivo.

    Returns:
        Lista de dicts con filename, file, abbr, name, pages
    """
    generated = []

    for index, block in enumerate(grouped, start=1):
        c     = block[0]["classification"]
        pages = [item["page_number"] for item in block]

        writer = PdfWriter()
        for item in block:
            writer.add_page(reader.pages[item["page_number"] - 1])

        buffer = io.BytesIO()
        writer.write(buffer)
        buffer.seek(0)

        generated.append({
            "filename": f"{c['code']}_{c['abbr']}_Documento_{index}.pdf",
            "file":     buffer.getvalue(),
            "abbr":     c["abbr"],
            "name":     c["name"],
            "group":    c["group"],
            "pages":    pages,
        })

    return generated


def generate_merged_by_type(reader: PdfReader, results: list[dict]) -> list[dict]:
    """
    Agrupa TODAS las páginas del mismo tipo documental y genera
    un único PDF por tipo — sin importar si están dispersas en el documento.

    Returns:
        Lista de dicts con filename, file, abbr, name, group, pages
        Ordenada por código documental.
    """
    type_groups = group_by_type(results)
    generated   = []

    for abbr, pages_in_group in sorted(type_groups.items()):
        c     = pages_in_group[0]["classification"]
        pages = [item["page_number"] for item in pages_in_group]

        writer = PdfWriter()
        for item in pages_in_group:
            writer.add_page(reader.pages[item["page_number"] - 1])

        buffer = io.BytesIO()
        writer.write(buffer)
        buffer.seek(0)

        pages_label = ", ".join(str(p) for p in pages)

        generated.append({
            "filename": f"{c['code']}_{c['abbr']}_COMPLETO.pdf",
            "file":     buffer.getvalue(),
            "abbr":     c["abbr"],
            "name":     c["name"],
            "group":    c["group"],
            "pages":    pages,
            "pages_label": pages_label,
        })

    return generated