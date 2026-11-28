# Caso: gestión de costos operativos en un proyecto de construcción

Análisis de la relación entre precios de materias primas (X, Y, Z) y el costo de dos equipos, con proyección de costos a 1, 3 y 6 meses y un agente de IA para consultar los resultados.

## Estructura del proyecto
- `Caso/`: enunciado de la prueba (PDF).
- `Datos/`: archivos CSV con los precios históricos.
- `Resultados/`: gráficos y tablas generados por el notebook.
- `Diagramas/`: arquitectura propuesta en Azure y diagrama de secuencias.
- `Agente/`: agente de IA (`agente.py`), su prompt (`prompt.md`) y sus herramientas (`herramientas/`).
- `analisis.ipynb`: análisis completo, paso a paso.
- `requirements.txt`: librerías necesarias.

## Cómo ejecutarlo
1. Crear el entorno virtual e instalar las librerías:
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt

2. Abrir `analisis.ipynb` en VS Code, elegir el kernel `.venv` y usar **Run All**. Esto genera los archivos de `Resultados/`.

Requiere Python 3.10 o superior (probado con 3.13).

## Agente de IA
1. Crear una clave de API en Google AI Studio y guardarla en un archivo `.env` en la raíz del proyecto:
GOOGLE_API_KEY=tu_clave

2. Ejecutar el agente (después de correr el notebook):
cd Agente
...venv\Scripts\python.exe agente.py

El agente usa un modelo Gemini y seis herramientas. La búsqueda de contexto de mercado puede fallar por la cuota del plan gratuito; en ese caso el agente responde solo con el análisis.

## Resultados principales
- Equipo 1 depende de Y. Equipo 2 depende de Z y de Y. X se descarta.
- Error de los modelos: ~1,5% en el periodo de prueba, con los precios reales de los insumos.
- Horizonte recomendado: 3 meses. A 6 meses la incertidumbre es muy alta.
- Los intervalos del 90% son optimistas: en la verificación contuvieron el precio real entre el 67% y el 87% de las veces.