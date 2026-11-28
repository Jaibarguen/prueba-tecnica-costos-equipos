import os
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai

# Carga la clave desde el archivo .env de la raíz del proyecto
load_dotenv(Path(__file__).resolve().parents[1] / ".env")

MODELOS = ["gemini-3.5-flash", "gemini-3.5-flash-lite"]   # se prueban en este orden

cliente = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))


def probar(modelo):
    """Intenta hasta 3 veces con un modelo. Devuelve el texto o None si no pudo."""
    for intento in range(1, 4):
        try:
            respuesta = cliente.models.generate_content(
                model=modelo,
                contents="Responde solo con la palabra: listo",
            )
            return respuesta.text
        except Exception as error:
            print(f"{modelo}, intento {intento}: {str(error)[:120]}")
            time.sleep(5)
    return None


funciono = False
for modelo in MODELOS:
    texto = probar(modelo)
    if texto:
        print(f"Funciona con {modelo}: {texto}")
        funciono = True
        break
