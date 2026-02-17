"""
grouping_service.py — Agrupa páginas por tipo documental.

Lógica de separación:
  - Mismo tipo + is_strong_start=True  → nuevo documento
  - Mismo tipo + is_strong_start=False → continúa el mismo documento
  - Tipo diferente                     → nuevo documento siempre
"""

import re


def _is_new_document(current: dict, prev: dict) -> bool:
    """
    Decide si una página inicia un nuevo documento aunque sea del mismo tipo.

    Criterios:
      1. is_strong_start=True  → el clasificador detectó inicio claro
      2. Tipo diferente        → siempre nuevo documento
      3. Mismo tipo + encabezado repetido → nuevo documento del mismo tipo
    """
    curr_class = current["classification"]
    prev_class = prev["classification"]

    # Tipo diferente → siempre nuevo bloque
    if curr_class["abbr"] != prev_class["abbr"]:
        return True

    # Mismo tipo + inicio fuerte detectado → nuevo documento
    if curr_class["is_strong_start"]:
        return True

    # Mismo tipo + detectar encabezados que indican inicio de documento
    text = current["text"].strip()[:300].lower()
    new_doc_signals = [
        r"^historia\s+cl[ií]nica",
        r"^epicrisis",
        r"^hoja\s+de\s+evoluci[oó]n",
        r"^resumen\s+de\s+atenci[oó]n",
        r"^descripci[oó]n\s+quir[uú]rgica",
        r"^registro\s+de\s+anestesia",
        r"^factura",
        r"^orden\s+m[eé]dica",
        r"^urgencias",
        r"^traslado",
        r"paciente\s*:",        # Nuevo paciente = nuevo documento
        r"fecha\s+de\s+ingreso\s*:",
        r"n[uú]mero\s+de\s+historia",
    ]

    for signal in new_doc_signals:
        if re.search(signal, text, re.IGNORECASE | re.MULTILINE):
            return True

    return False


def detect_blocks(results: list[dict]) -> list[list[dict]]:
    """
    Agrupa páginas en bloques documentales.
    Abre nuevo bloque cuando detecta inicio de nuevo documento.
    """
    blocks        = []
    current_block = []

    for item in results:
        if not current_block:
            current_block.append(item)
            continue

        if _is_new_document(item, current_block[-1]):
            blocks.append(current_block)
            current_block = [item]
        else:
            current_block.append(item)

    if current_block:
        blocks.append(current_block)

    return blocks


def group_by_type(results: list[dict]) -> dict[str, list[dict]]:
    """
    Agrupa TODAS las páginas del mismo tipo en un dict.
    Usado por generate_merged_by_type en export_service.
    """
    groups: dict[str, list[dict]] = {}

    for item in results:
        abbr = item["classification"]["abbr"]
        if abbr not in groups:
            groups[abbr] = []
        groups[abbr].append(item)

    return groups


def group_consecutive_pages(results: list[dict]) -> list[list[dict]]:
    """Alias de detect_blocks — usado en app.py."""
    return detect_blocks(results)