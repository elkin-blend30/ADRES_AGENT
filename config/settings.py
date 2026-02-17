"""
config/settings.py — Todas las variables de configuración desde .env
Sin valores quemados en el código.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ── API ────────────────────────────────────────────────────
GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")

# ── Modelo ─────────────────────────────────────────────────
MODEL_NAME: str    = os.getenv("MODEL_NAME", "llama-3.3-70b-versatile")
TEMPERATURE: float = float(os.getenv("TEMPERATURE", "0.2"))
MAX_TOKENS: int    = int(os.getenv("MAX_TOKENS", "4096"))

# ── Clasificación ──────────────────────────────────────────
# Después
FALLBACK_CODE: str  = os.getenv("FALLBACK_CODE", "099")
FALLBACK_ABBR: str  = os.getenv("FALLBACK_ABBR", "OTR")
FALLBACK_NAME: str  = os.getenv("FALLBACK_NAME", "Otros")
FALLBACK_GROUP: str = os.getenv("FALLBACK_GROUP", "Sin Clasificar")

# ── Límite de texto enviado al LLM por página ──────────────
MAX_TEXT_PER_PAGE: int = int(os.getenv("MAX_TEXT_PER_PAGE", "6000"))

# ── Carpeta de salida ──────────────────────────────────────
OUTPUT_FOLDER: str = os.getenv("OUTPUT_FOLDER", "uploads/output")

# ── Validación al arrancar ─────────────────────────────────
def validate() -> tuple[bool, str]:
    if not GROQ_API_KEY:
        return False, (
            "GROQ_API_KEY no configurada. "
            "Agrégala al archivo .env y reinicia la aplicación."
        )
    return True, ""