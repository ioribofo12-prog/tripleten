# Vehicle Market | Análisis de anuncios de vehículos

**Jorge Luis Bustos Gonzalez · Data Analytics · TripleTen**

Aplicación de análisis exploratorio en Python que permite comparar segmentos de vehículos anunciados, explorar su relación entre precio y odómetro y revisar la calidad de los datos antes de tomar decisiones de análisis.

## Resumen ejecutivo

| Indicador | Resultado del CSV histórico |
| --- | ---: |
| Anuncios | **51,525** |
| Variables | 13 |
| Periodo de publicación | 2018-05-01 a 2019-04-19 |
| Precio mediano anunciado | **9,000** |
| Odómetro mediano (valores registrados) | 113,000 |
| Días publicados (mediana) | 33 |
| Correlación precio–odómetro (Pearson) | −0.4203 |
| Pares completos para la correlación | 43,633 |

![Comparación de volumen y precio mediano de los cinco tipos de mayor volumen](results/market_overview.png)

### Hallazgos

1. **Volumen:** SUV (12,405), truck (12,353) y sedan (12,154) concentran aproximadamente el 71.6% de los anuncios.
2. **Segmentación:** truck tiene un precio mediano de 14,995, frente a 8,900 para SUV y 5,995 para sedan; comparar grupos de vehículos puede ayudar a estudiar diferencias de precio. El año, la condición y otros factores también pueden intervenir.
3. **Relación de variables:** entre los anuncios con ambos valores disponibles, la correlación precio–odómetro es negativa moderada (−0.4203). Es una asociación descriptiva, no prueba de causalidad.
4. **Calidad:** faltan 7,892 lecturas de odómetro (15.32%). No se sustituyen por cero ni por otros valores inventados; la mediana y la correlación usan sus muestras válidas. No se interpreta automáticamente un dato ausente de `is_4wd` como un vehículo sin tracción integral.

## Dashboard interactivo

- Filtros por tipo, condición, combustible y rango de precio.
- Indicadores de volumen, precio, odómetro y días publicados.
- Histogramas, dispersión interactiva con muestreo reproducible y comparación de medianas por segmento.
- Tablas de completitud y descarga de la selección en CSV.

## Metodología

1. Validación de columnas y carga desde una ruta relativa al archivo de la aplicación.
2. Normalización de tipos numéricos, fecha y texto; valores numéricos inválidos se marcan como faltantes.
3. Análisis exploratorio: medianas por valores válidos, frecuencias por tipo de vehículo y correlaciones sobre pares completos.
4. Visualización: para histogramas se omite únicamente la cola superior al percentil 99 de la selección, sin cambiar los indicadores; la dispersión utiliza hasta 4,000 pares con semilla fija.
5. Validación mediante pruebas unitarias contra el archivo real y casos límite.

## Tecnologías

Python · pandas · Plotly · Streamlit · Jupyter Notebook · unittest · Matplotlib (reporte estático)

## Ejecutar localmente

Se recomienda Python 3.11 o 3.12. Desde la terminal:

```bash
git clone https://github.com/ioribofo12-prog/tripleten.git
cd tripleten/proyecto7
python -m venv .venv
```

Activar el entorno en Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

En macOS o Linux: `source .venv/bin/activate`.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

El archivo `vehicles_us.csv` ya forma parte del repositorio original. No necesitas descargarlo por separado. La interfaz abrirá su dirección local en el navegador.

### Pruebas y reproducción de resultados

```bash
python -m unittest discover -s tests -v
python -m pip install -r requirements-report.txt
python build_report.py
```

Las siete pruebas del módulo analítico fueron ejecutadas con los datos originales y pandas 2.2.3. Se comprobó además la sintaxis de `app.py`. La ejecución y el despliegue de Streamlit todavía deben verificarse en un entorno con todas las dependencias instaladas.

## Estructura

| Archivo | Propósito |
| --- | --- |
| [app.py](app.py) | Dashboard de Streamlit |
| [analysis_utils.py](analysis_utils.py) | Carga, filtros, agregaciones y métricas comprobables |
| [notebooks/EDA.ipynb](notebooks/EDA.ipynb) | Notebook exploratorio original del bootcamp |
| [vehicles_us.csv](vehicles_us.csv) | Archivo histórico original (sin modificaciones) |
| [results/summary.json](results/summary.json) | Indicadores calculados |
| [results/vehicles_by_type.csv](results/vehicles_by_type.csv) | Resultados agrupados |
| [results/missing_values.csv](results/missing_values.csv) | Reporte de calidad |
| [build_report.py](build_report.py) | Generación de resultados y gráfico |
| [tests/test_analysis.py](tests/test_analysis.py) | Pruebas automatizadas |

## Alcance y limitaciones

- Datos históricos de anuncios, no ventas completadas ni cotizaciones actuales. No se conoce la representatividad de la muestra respecto a todo el mercado.
- No se predice el precio de un vehículo; el objetivo es exploración y comparación.
- Unidades de precio y odómetro conservadas tal como aparecen en el CSV; el archivo no declara de forma explícita la moneda ni la unidad de distancia.
- Los datos proceden del proyecto educativo de TripleTen ya existente en este repositorio. Se conserva el dataset original y el notebook, y no se añaden datos de terceros.

## English summary

Interactive dashboard for historical vehicle listings, built with Python, pandas, Plotly and Streamlit. The project includes reproducible descriptive analytics, segment comparisons, missing-data reporting and automated tests. It explores 51,525 historical listings and does not attempt to predict market values or infer completed sales.

[GitHub de Jorge Bustos](https://github.com/ioribofo12-prog) · [LinkedIn](https://www.linkedin.com/in/jorge-bustos-gonzalez-323451405/)
