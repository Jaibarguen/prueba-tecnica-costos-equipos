"""
Agente de IA: responde preguntas sobre los resultados del análisis.
Combina un modelo de lenguaje (Gemini), las herramientas de la carpeta
herramientas/ y la memoria de la conversación.
"""
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

from herramientas import (
    buscar_mercado,
    consultar_comparacion,
    consultar_horizontes,
    consultar_modelo,
    consultar_proyeccion,
    consultar_verificacion,
)

CARPETA = Path(__file__).resolve().parent      # carpeta Agente
load_dotenv(CARPETA.parent / ".env")           # el .env está en la raíz del proyecto

MODELOS = ["gemini-3.5-flash-lite", "gemini-3.7-flash", "gemini-3.1-flash-lite"]
HERRAMIENTAS = [
    buscar_mercado,
    consultar_proyeccion,
    consultar_horizontes,
    consultar_verificacion,
    consultar_modelo,
    consultar_comparacion,
]

instrucciones = (CARPETA / "prompt.md").read_text(encoding="utf-8")
cliente = genai.Client(
    api_key=os.getenv("GOOGLE_API_KEY"),
    http_options=types.HttpOptions(timeout=30000),   # espera máxima por respuesta: 30 segundos (en milisegundos)
)


def elegir_modelo():
    """Prueba los modelos en orden y devuelve el primero que responde."""
    for modelo in MODELOS:
        for intento in range(1, 4):
            try:
                cliente.models.generate_content(model=modelo, contents="Responde solo: listo")
                return modelo
            except Exception as error:
                print(f"{modelo}, intento {intento} falló: {str(error)[:80]}")
                time.sleep(5 * intento)
    return None

def crear_chat(modelo):
    """Crea la conversación. El chat guarda el historial: esa es la memoria del agente."""
    return cliente.chats.create(
        model=modelo,
        config=types.GenerateContentConfig(
            system_instruction=instrucciones,
            tools=HERRAMIENTAS,
        ),
    )


def preguntar(chat, texto):
    """Envía la pregunta al modelo. Si el servicio está saturado, reintenta hasta 3 veces."""
    for intento in range(1, 6):
        try:
            return chat.send_message(texto)
        except Exception as error:
            print(f"(intento {intento} falló: {str(error)[:100]})")
            time.sleep(3)
    return None


if __name__ == "__main__":
    modelo = MODELOS[0]
    print(f"Usando el modelo {modelo}")
    chat = crear_chat(modelo)
    print("Agente listo. Escribe tu pregunta (o 'salir' para terminar).")
    while True:
        pregunta = input("\nTú: ").strip()
        if pregunta.lower() in ("salir", "exit"):
            break
        if not pregunta:
            continue
        inicio = time.time()
        respuesta = preguntar(chat, pregunta)
        print(f"\n(respondió en {time.time() - inicio:.1f} segundos)")
        if respuesta is None:
            print("\nNo pude obtener respuesta. Intenta de nuevo en unos minutos.")
            continue
        print("\nAgente:", respuesta.text)