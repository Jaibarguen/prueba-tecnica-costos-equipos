# Documentación del código

Este documento describe cómo está organizado el proyecto, qué hace cada archivo y las decisiones técnicas principales. Para ejecutar el proyecto, ver el `README.md`.

## 1. Estructura

```
proyecto/
├── Caso/                  Enunciado de la prueba (PDF)
├── Datos/                 CSV con los precios históricos
├── Resultados/            Tablas y gráficos generados por el notebook
├── Diagramas/             Arquitectura en Azure y diagrama de secuencias
├── Agente/
│   ├── herramientas/
│   │   ├── __init__.py    Reúne las herramientas para importarlas
│   │   ├── resultados.py  Herramientas que leen los resultados del análisis
│   │   └── mercado.py     Herramienta de contexto externo de mercado
│   ├── prompt.md          Instrucciones del agente
│   ├── agente.py          Agente conversacional
│   ├── prueba_conexion.py Prueba de conexión con el modelo
│   └── probar_modelos.py  Lista los modelos disponibles para la clave
├── analisis.ipynb         Análisis completo
├── requirements.txt       Librerías necesarias
└── README.md
```

## 2. Notebook de análisis (`analisis.ipynb`)

El notebook se ejecuta de arriba hacia abajo y guarda sus resultados en `Resultados/`.

| Paso | Qué hace | Archivos que genera |
|---|---|---|
| 1. Carga y revisión | Lee `Datos/historico_equipos.csv`, usa la fecha como índice y revisa filas, rango de fechas y faltantes | `01_series.png` |
| 2. Exploración | Normaliza las series (base 100) y compara correlaciones entre precios y entre cambios diarios, para evitar correlaciones espurias | `02_series_normalizadas.png`, `02_correlaciones.png` |
| 3. Modelos | Separa entrenamiento (2010-2021) y prueba (2022-2023), compara combinaciones de insumos con regresión lineal sobre logaritmos, ajusta los modelos finales y hace comprobaciones adicionales (sobreajuste y R² con cambios diarios) | `03_comparacion_modelos.csv`, `03_real_vs_modelo.png`, `03_modelos_finales.csv` |
| 4. Proyección | Simula escenarios de los insumos, calcula el costo de los equipos, justifica el horizonte y verifica los intervalos con datos del pasado | `04_proyeccion.png`, `04_proyeccion_mensual.csv`, `04_horizontes.csv`, `04_verificacion_intervalos.csv` |

### Decisiones técnicas

- **Logaritmos de los precios.** Con logaritmos, cada coeficiente se interpreta como el cambio porcentual del equipo ante un cambio de 1% del insumo.
- **Modelos finales.** Equipo 1 con Y; Equipo 2 con Y y Z. X se descarta porque no mejora el error.
- **Validación temporal.** Se entrena con los datos más antiguos y se prueba con los más recientes; nunca se mezclan al azar.
- **Proyección.** Los precios futuros de Y y Z no se conocen, así que se simulan 1.000 escenarios sorteando cambios diarios históricos (a los que se les resta su promedio, para no suponer tendencia). Con cada escenario se calcula el equipo con su modelo y se suma un error sorteado de los residuos. Los rangos son los percentiles 5 y 95.
- **Horizonte.** Se simulan 126 días hábiles (6 meses). Se compara el ancho del rango a 1, 3 y 6 meses (21, 63 y 126 días hábiles) y se propone 3 meses.
- **Verificación.** El método se repite en 39 fechas del pasado, usando solo la información disponible en cada una, y se mide con qué frecuencia el precio real queda dentro del rango del 90% y cómo se compara el error con un pronóstico ingenuo.
- **Semilla fija.** Las simulaciones usan una semilla para que los resultados se puedan repetir.

## 3. Agente de IA (`Agente/`)

El agente responde preguntas sobre los resultados del análisis. Se ejecuta en la terminal y requiere haber corrido antes el notebook (las herramientas leen `Resultados/`).

### `agente.py`
- **`crear_chat(modelo)`**: crea la conversación con el modelo, el prompt y las herramientas. El objeto de chat guarda el historial, que es la memoria del agente.
- **`preguntar(chat, texto)`**: envía la pregunta al modelo y, si el servicio está saturado o falla, reintenta varias veces.
- **Bucle principal**: lee la pregunta del usuario, la envía al agente e imprime la respuesta. Se termina con `salir`.
- **`MODELOS`**: lista de modelos Gemini; el agente usa el primero.
- La clave se lee del archivo `.env` (variable `GOOGLE_API_KEY`), que no se sube al repositorio.

### `prompt.md`
Instrucciones fijas del agente: su rol, el contexto del análisis y las reglas de comportamiento. Las más importantes: toda cifra debe salir de una herramienta (nunca inventar), entregar siempre el rango junto con la mediana, aclarar que los intervalos resultaron optimistas, no dar recomendaciones de compra como certezas, separar "Según el análisis" de "Contexto externo" y responder en texto plano.

### `herramientas/resultados.py`
Cada función lee una tabla de `Resultados/`, filtra por equipo (1 o 2) y devuelve una lista de datos. Los tipos y los docstrings son importantes: el modelo de lenguaje los lee para saber cuándo y cómo usar cada herramienta.

| Función | Qué devuelve |
|---|---|
| `consultar_proyeccion(equipo, mes)` | Costo proyectado por mes (percentil 5, mediana y percentil 95) |
| `consultar_horizontes(equipo)` | Rango del precio a 1, 3 y 6 meses y su amplitud |
| `consultar_verificacion(equipo)` | Cobertura del rango del 90% en el pasado y error frente al pronóstico ingenuo |
| `consultar_modelo(equipo)` | Insumos, coeficientes y R² del modelo final |
| `consultar_comparacion(equipo)` | Error de cada combinación de insumos probada |

Funciones auxiliares: `_nombre` convierte 1 o 2 en el nombre que usan las tablas, y `_registrar` muestra en pantalla qué herramienta usa el agente y con qué datos.

### `herramientas/mercado.py`
- **`buscar_mercado(tema)`**: hace una consulta a Gemini con la búsqueda de Google activada para obtener contexto externo reciente (tendencias de precios, noticias del sector, contexto económico). Si falla, devuelve un mensaje en lugar de detener el agente.
- **`_fuentes(respuesta)`**: extrae los títulos de las páginas que usó la búsqueda.

### Otros archivos
- **`prueba_conexion.py`**: comprueba que la clave y el modelo funcionan.
- **`probar_modelos.py`**: prueba los modelos disponibles para la clave y marca cuáles responden.

## 4. Limitaciones conocidas

- Los modelos explican bien el nivel de los precios, pero solo una parte de los cambios diarios (R² de 0,13 a 0,27 con cambios diarios).
- Los intervalos del 90% resultaron optimistas: en la verificación contuvieron el precio real entre el 67% y el 87% de las veces.
- El modelo no supera de forma clara a un pronóstico ingenuo; su aporte es identificar qué insumos determinan cada equipo y cuantificar el rango de costos.
- La herramienta de contexto externo depende de la cuota del plan gratuito de la API; si se excede, el agente responde solo con el análisis.
- Los insumos X, Y y Z están anonimizados en los datos, por lo que el agente no conoce a qué materias primas reales corresponden.
- Los datos llegan hasta agosto de 2023; la información externa corresponde a la fecha de consulta.
