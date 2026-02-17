"""
classification_service.py — Clasificación optimizada para cualquier cantidad de páginas.
"""

import time
import re
import hashlib
import streamlit as st
from groq import Groq, RateLimitError
from config.settings import (
    GROQ_API_KEY, MODEL_NAME, TEMPERATURE,
    FALLBACK_CODE, FALLBACK_ABBR, FALLBACK_NAME, FALLBACK_GROUP,
)
from services.rules_engine import RULES, rule_based_classification

client = Groq(api_key=GROQ_API_KEY)

DOCUMENT_TYPES: dict = {
    rule["abbr"]: {
        "code":  rule["code"],
        "abbr":  rule["abbr"],
        "name":  rule["name"],
        "group": rule["group"],
    }
    for rule in RULES
}

CATALOG_DESCRIPTION: str = "\n".join(
    f"{abbr} ({info['code']}): {info['name']} — Grupo: {info['group']}"
    for abbr, info in DOCUMENT_TYPES.items()
)

LLM_TEXT_LIMIT  = 600
CACHE_TEXT_SIZE = 200
EMPTY_THRESHOLD = 50

_classification_cache: dict[str, dict] = {}


def _text_hash(text: str) -> str:
    sample = text.strip()[:CACHE_TEXT_SIZE].lower()
    return hashlib.md5(sample.encode()).hexdigest()


def _fallback_result(justification: str = "Sin coincidencia.", is_strong_start: bool = False) -> dict:
    return {
        "code":            FALLBACK_CODE,
        "abbr":            FALLBACK_ABBR,
        "name":            FALLBACK_NAME,
        "group":           FALLBACK_GROUP,
        "justification":   justification,
        "is_strong_start": is_strong_start,
    }


def _extract_retry_seconds(error_message: str) -> int:
    match = re.search(r'(\d+)m(\d+(?:\.\d+)?)s', str(error_message))
    if match:
        return int(int(match.group(1)) * 60 + float(match.group(2))) + 2
    match = re.search(r'(\d+(?:\.\d+)?)s', str(error_message))
    if match:
        return int(float(match.group(1))) + 2
    return 15


def _classify_with_llm(text: str, retry: bool = True) -> dict | None:
    key = _text_hash(text)
    if key in _classification_cache:
        cached = _classification_cache[key].copy()
        cached["justification"] = "Clasificado por cache (texto similar visto antes)."
        return cached

    prompt = f"""Auditor documental ADRES Colombia.

Tipos disponibles:
{CATALOG_DESCRIPTION}

Responde SOLO con la abreviatura (FAC, EPI, HEV, OTR, etc.).
Sin explicaciones. Sin texto adicional.

Fragmento:
{text[:LLM_TEXT_LIMIT]}"""

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            temperature=TEMPERATURE,
            max_tokens=8,
            timeout=10,
        )
        abbr = response.choices[0].message.content.strip().upper()

        if abbr in DOCUMENT_TYPES:
            result = {
                **DOCUMENT_TYPES[abbr],
                "justification":   "Clasificado por LLM (Groq).",
                "is_strong_start": True,
            }
            _classification_cache[key] = result.copy()
            return result

        return None

    except RateLimitError as e:
        if retry:
            wait = _extract_retry_seconds(str(e))
            countdown = st.empty()
            for remaining in range(wait, 0, -1):
                countdown.warning(
                    f"⏳ Límite de Groq alcanzado — reanudando en **{remaining}s**...  \n"
                    f"El proceso continúa automáticamente."
                )
                time.sleep(1)
            countdown.empty()
            return _classify_with_llm(text, retry=False)
        return None

    except Exception as e:
        print(f"[LLM Error] {type(e).__name__}: {e}")
        return None


def _classify_by_context(text: str, prev: dict | None) -> dict | None:
    if len(text.strip()) < EMPTY_THRESHOLD and prev:
        return {
            **prev,
            "justification":   "Página con poco texto — hereda clasificación anterior.",
            "is_strong_start": False,
        }
    return None


def classify_page(text: str, prev_classification: dict | None = None) -> dict:

    # Nivel 1: contexto
    result = _classify_by_context(text, prev_classification)
    if result:
        return result

    # Nivel 2: reglas locales
    result = rule_based_classification(text)
    if result:
        result["is_strong_start"] = True
        return result

    # Nivel 3: LLM DESACTIVADO TEMPORALMENTE — se reactiva mañana
    # result = _classify_with_llm(text)
    # if result:
    #     return result

    # Nivel 4: OTR directo
    return _fallback_result(
        justification="Clasificado por reglas locales — LLM en pausa por límite diario.",
        is_strong_start=False,
    )


def clear_cache():
    """Limpia el cache — llamar al inicio de cada documento nuevo."""
    global _classification_cache
    _classification_cache = {}