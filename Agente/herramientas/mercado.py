"""
Herramienta de contexto externo: busca en la web información reciente del mercado
(tendencias de precios, noticias del sector, contexto económico) usando la
búsqueda de Google integrada en Gemini.
"""
import os
from datetime import date
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv(Path(__file__).resolve().parents[2] / ".env")   # .env en la raíz del proyecto

MODELO_BUSQUEDA = "gemini-3.7-flash"    
cliente = genai.Client(
    api_key=os.getenv("GOOGLE_API_KEY"),
    http_options=types.HttpOptions(timeout=30000),   # espera máxima: 30 segundos
)


def _fuentes(respuesta):
    """Títulos de las páginas web que usó la búsqueda (si el modelo las devuelve)."""
    try:
        fragmentos = respuesta.candidates[0].grounding_metadata.grounding_chunks or []
        return sorted({f.web.title for f in fragmentos if f.web and f.web.title})
    except Exception:
        return []


def buscar_mercado(tema: str) -> str:
    """Busca en la web información externa y reciente del mercado: tendencias de precios,
    noticias del sector y contexto económico. tema: texto de búsqueda, por ejemplo
    'precios de materias primas para construcción' o 'tendencia de precios de equipos de construcción'."""
    print(f"\n[Herramienta usada: buscar_mercado(tema={tema!r})]")
    try:
        respuesta = cliente.models.generate_content(
            model=MODELO_BUSQUEDA,
            contents=(
                f"Hoy es {date.today():%d/%m/%Y}. Resume en máximo 6 líneas, en español y "
                f"con fechas, lo más reciente sobre: {tema}. "
                "Si no encuentras información confiable, dilo."
            ),
            config=types.GenerateContentConfig(
                tools=[types.Tool(google_search=types.GoogleSearch())]
            ),
        )
        texto = respuesta.text or "La búsqueda no devolvió información."
        fuentes = _fuentes(respuesta)
        if fuentes:
            texto += "\nFuentes: " + ", ".join(fuentes)
        return texto
    except Exception as error:
        print(f"\n[Error en buscar_mercado: {error}]")
        return f"No se pudo consultar la web en este momento ({str(error)[:80]})."