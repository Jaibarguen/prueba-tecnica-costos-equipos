"""
Herramientas que leen los resultados del análisis (carpeta Resultados/).
"""
from pathlib import Path

import pandas as pd

# Estructura: proyecto/Agente/herramientas/resultados.py
# parents[0] = herramientas, parents[1] = Agente, parents[2] = proyecto
RUTA = Path(__file__).resolve().parents[2] / "Resultados"


def _nombre(equipo):
    """Convierte 1 o 2 en el nombre que usan las tablas ('Price_Equipo1')."""
    if equipo not in (1, 2):
        raise ValueError("El equipo debe ser 1 o 2")
    return f"Price_Equipo{equipo}"

def _registrar(herramienta, **argumentos):
    """Muestra en pantalla qué herramienta usa el agente y con qué datos."""
    datos = ", ".join(f"{clave}={valor!r}" for clave, valor in argumentos.items())
    print(f"\n[Herramienta usada: {herramienta}({datos})]")

def consultar_proyeccion(equipo: int, mes: str = "") -> list:
    """Proyección mensual del costo: percentil 5, mediana y percentil 95.
    equipo: 1 o 2. mes: texto 'AAAA-MM' (por ejemplo '2023-11'); si no se indica, devuelve todos."""
    _registrar("consultar_proyeccion", equipo=equipo, mes=mes)
    tabla = pd.read_csv(RUTA / "04_proyeccion_mensual.csv")
    tabla = tabla[tabla["equipo"] == _nombre(equipo)]
    if mes:
        tabla = tabla[tabla["mes"] == mes]
    return tabla.to_dict(orient="records")


def consultar_horizontes(equipo: int) -> list:
    """Rango del precio a 1, 3 y 6 meses, y su amplitud en porcentaje."""
    _registrar("consultar_horizontes", equipo=equipo)
    tabla = pd.read_csv(RUTA / "04_horizontes.csv")
    tabla = tabla[tabla["equipo"] == _nombre(equipo)]
    return tabla.to_dict(orient="records")


def consultar_verificacion(equipo: int) -> list:
    """Qué tan confiables fueron los rangos en el pasado: porcentaje de veces
    que el precio real quedó dentro del rango del 90% y error frente al pronóstico ingenuo."""
    _registrar("consultar_verificacion", equipo=equipo)
    tabla = pd.read_csv(RUTA / "04_verificacion_intervalos.csv")
    tabla = tabla[tabla["equipo"] == _nombre(equipo)]
    return tabla.to_dict(orient="records")


def consultar_modelo(equipo: int) -> list:
    """Modelo final del equipo: insumos que usa, coeficientes y R²."""
    _registrar("consultar_modelo", equipo=equipo)
    tabla = pd.read_csv(RUTA / "03_modelos_finales.csv")
    tabla = tabla[tabla["equipo"] == _nombre(equipo)]
    return tabla.to_dict(orient="records")


def consultar_comparacion(equipo: int) -> list:
    """Error promedio (%) de cada combinación de insumos probada para el equipo."""
    _registrar("consultar_comparacion", equipo=equipo)
    tabla = pd.read_csv(RUTA / "03_comparacion_modelos.csv")
    tabla = tabla[tabla["equipo"] == _nombre(equipo)]
    return tabla.to_dict(orient="records")


if __name__ == "__main__":
    # Prueba rápida: imprime un ejemplo de cada herramienta
    print(consultar_proyeccion(1, "2023-11"))
    print(consultar_horizontes(2))
    print(consultar_verificacion(1))
    print(consultar_modelo(2))
    print(consultar_comparacion(1))