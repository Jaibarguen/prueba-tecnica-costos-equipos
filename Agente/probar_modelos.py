import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

load_dotenv(Path(__file__).resolve().parents[1] / ".env")
cliente = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

# Variantes que no sirven para chat con texto
OMITIR = ("image", "tts", "live", "audio", "embedding", "robotics", "computer")

for m in cliente.models.list():
    nombre = m.name.replace("models/", "")
    if "flash" not in nombre or any(palabra in nombre for palabra in OMITIR):
        continue
    try:
        cliente.models.generate_content(model=nombre, contents="Responde solo: listo")
        print("FUNCIONA", nombre)
    except Exception as error:
        print("falla   ", nombre, "->", str(error)[:60])