

# 🚀 Smart City Data Pipeline — Tráfico y Calidad del Aire en Madrid

Pipeline completo de **Data Engineering en Python** que ingesta, procesa y analiza datos reales de **tráfico urbano y calidad del aire de Madrid** obtenidos desde el portal de datos abiertos del Ayuntamiento.

El sistema implementa un flujo de datos de extremo a extremo que incluye:

- ingestión de datos desde fuentes externas
- validación y control de calidad de datasets
- transformación y agregación de datos
- almacenamiento optimizado en formato Parquet
- carga en una base de datos analítica SQLite
- ejecución automática de consultas SQL analíticas
- generación de datasets analíticos y reportes de calidad

Este proyecto simula una **arquitectura real de ingeniería de datos**, utilizando un pipeline modular inspirado en los sistemas utilizados en entornos profesionales de datos.

Durante el desarrollo se utilizó **Inteligencia Artificial como herramienta de apoyo**, principalmente para acelerar el desarrollo del pipeline, mejorar la arquitectura del código y optimizar la documentación técnica.
---

# 🎯 Objetivo del Proyecto

El objetivo de este proyecto es simular un **pipeline real de ingeniería de datos**, reproduciendo las principales etapas utilizadas en entornos profesionales:

✔ Ingestión de datos desde fuentes externas
✔ Validación de datasets
✔ Transformación y limpieza de datos
✔ Almacenamiento eficiente en formato Parquet
✔ Generación de datasets analíticos
✔ Monitorización automática de calidad de datos

Este proyecto está orientado a **demostrar habilidades de Data Engineering** en un entorno cercano a producción.

---

# 🏗 Arquitectura del Pipeline

El flujo de datos sigue la siguiente arquitectura:

```
FUENTES DE DATOS
│
├── XML de tráfico
├── CSV de calidad del aire
│
▼
INGESTIÓN
Descarga de datos desde el portal de datos abiertos
│
▼
VALIDACIÓN
Verificación de estructura, columnas y consistencia
│
▼
TRANSFORMACIÓN
Limpieza de datos y agregación temporal
│
▼
ALMACENAMIENTO
Datasets guardados en formato Parquet
│
▼
CARGA A BASE DE DATOS
Carga automática en base de datos SQLite
│
▼
ANÁLISIS SQL
Consultas analíticas automáticas sobre los datasets
│
▼
MONITORIZACIÓN
Reporte automático de calidad de datos
```

Esta arquitectura está inspirada en **pipelines de datos utilizados en entornos profesionales de Data Engineering**.

---

## 📊 Diagrama del Pipeline

```mermaid
flowchart TD

A[🌍 Fuentes de Datos] --> B[🚗 Datos de Tráfico XML]
A --> C[🌫 Datos de Calidad del Aire CSV]

B --> D[📥 Ingestión]
C --> D

D --> E[✔ Validación]

E --> F[🔧 Transformación]

F --> G[🗄 Almacenamiento Parquet]

G --> H[🗃 Base de Datos SQLite]

H --> I[📊 Consultas SQL]

I --> J[📈 Datasets Analíticos]

J --> K[🛠 Monitorización y Reporte de Calidad]
```

---

# 📂 Estructura del Proyecto

```
madrid-smartcity-data-pipeline
│
├── src
│   ├── ingestion
│   ├── validation
│   ├── transformation
│   ├── analytics
│   └── monitoring
│
├── data
│   ├── raw
│   ├── processed
│   └── analytics
│
├── notebook
│
├── outputs
│   ├── figures
│   └── data_quality_report.txt
│
└── run_pipeline.py
```

Cada módulo del proyecto tiene una responsabilidad específica dentro del pipeline.

---

# 🗄 Capas de Datos

El pipeline utiliza una arquitectura de **tres capas**, inspirada en los modelos de Data Lake modernos.

## 🥉 Raw Layer

Contiene los datos originales tal como llegan desde la fuente.

```
data/raw
```

Ejemplo:

```
traffic_YYYYMMDD_HHMMSS.xml
```

Estos datos se almacenan sin modificaciones para permitir auditoría o reprocesamiento.

---

## 🥈 Processed Layer

Contiene datos **limpios y transformados** listos para su uso.

```
data/processed
```

Ejemplos de datasets generados:

```
traffic_history.parquet
air_quality_hourly.parquet
air_quality_daily.parquet
```

Estos datasets incluyen:

* formatos de fecha estandarizados
* estructura consistente
* valores depurados

---

## 🥇 Analytics Layer

Datasets diseñados específicamente para análisis.

```
data/analytics
```

Ejemplo:

```
cross_air_vs_traffic_hourly.parquet
```

Este dataset combina información de tráfico y contaminación por hora para facilitar análisis posteriores.

---

# 🗄 Base de Datos Analítica (SQLite)

Tras la fase de transformación, los datasets procesados se cargan automáticamente en una base de datos analítica **SQLite**.

Ubicación:

```
outputs/smartcity.db
```
La base de datos contiene las siguientes tablas:

- `air_quality_hourly`
- `air_quality_daily`
- `traffic_history`

Esto permite realizar consultas analíticas directamente utilizando SQL.

Ejemplo de consulta:

```sql
SELECT station_id, AVG(value) AS avg_pollution
FROM air_quality_hourly
GROUP BY station_id
ORDER BY avg_pollution DESC;
```

---

# 5️⃣ Mejorar sección de tecnologías
Reemplaza tu sección por esta:

```markdown
# 🧰 Tecnologías Utilizadas

- Python
- Pandas
- SQLite
- Parquet
- Requests
- XML Parsing
- Matplotlib
- Arquitectura modular de pipelines
- Monitorización automática de calidad de datos
- Inteligencia Artificial como asistente de desarrollo

---

# 🌍 Fuentes de Datos

## 🚗 Datos de Tráfico

Fuente: Portal de Datos Abiertos del Ayuntamiento de Madrid

Formato:

XML

Incluye información de sensores urbanos:

* intensidad del tráfico
* ocupación de la vía
* carga de tráfico
* nivel de servicio
* identificadores de ubicación

---

## 🌫 Datos de Calidad del Aire

Fuente: Portal de Datos Abiertos del Ayuntamiento de Madrid

Formato:

CSV

Incluye mediciones de estaciones de calidad del aire:

* concentración de contaminantes
* identificador de estación
* fecha y hora
* tipo de contaminante

---

# 📊 Monitorización de Calidad de Datos

El pipeline genera automáticamente un **reporte de calidad de datos** tras cada ejecución.

Ubicación:

```
outputs/data_quality_report.txt
```

El reporte incluye:

✔ número de filas por dataset
✔ porcentaje de valores nulos
✔ detección de duplicados
✔ rangos temporales
✔ cobertura del dataset cruzado

Esto permite identificar posibles problemas de calidad o inconsistencias en los datos.

---

# ⚙️ Ejecución del Pipeline

Para ejecutar todo el pipeline:

```
python run_pipeline.py
```

El sistema ejecutará automáticamente:

1️⃣ ingestión de datos
2️⃣ validación de datasets
3️⃣ transformación de datos
4️⃣ generación de datasets analíticos
5️⃣ reporte de calidad de datos
6️⃣ resumen final del pipeline

---

# 📦 Resultados Generados

Tras ejecutar el pipeline se generan los siguientes datasets:

```
data/processed/
    traffic_history.parquet
    air_quality_hourly.parquet
    air_quality_daily.parquet

data/analytics/
    cross_air_vs_traffic_hourly.parquet

outputs/
    data_quality_report.txt
```

Estos datasets pueden utilizarse para análisis posteriores o visualizaciones.

---

# ⚠ Limitaciones del Dataset

Los datasets de tráfico y calidad del aire pueden corresponder a **momentos temporales distintos**.

En el caso actual:

* calidad del aire → 2026-03-02
* tráfico → 2026-03-04

Debido a esta desalineación temporal, el dataset cruzado puede contener valores de tráfico faltantes.

Este tipo de problema es **muy común en pipelines de datos reales**, donde distintas fuentes no están sincronizadas temporalmente.

---

# 🧰 Tecnologías Utilizadas

🐍 Python
📊 Pandas
🗄 Parquet
🌐 Requests
📄 XML Parsing
📈 Matplotlib
⚙ Arquitectura modular de pipelines
🤖 Inteligencia Artificial como asistente de desarrollo

---

# 🚀 Posibles Mejoras Futuras

* ingestión automática periódica de datos
* ingestión en tiempo real
* mejor alineación temporal entre datasets
* desarrollo de dashboards de visualización
* orquestación del pipeline con Airflow o Prefect

---

## 📊 Resultados del Análisis

A partir de los datasets generados por el pipeline se realizaron algunos análisis exploratorios para observar posibles relaciones entre tráfico urbano y contaminación del aire.

### Intensidad de tráfico por hora

El dataset de tráfico permite observar la evolución de la intensidad del tráfico a lo largo del día a partir de sensores urbanos distribuidos por la ciudad.

### Niveles de contaminación

Los datos de calidad del aire muestran mediciones horarias de diferentes contaminantes registradas por estaciones de monitorización.

### Observaciones

Durante el análisis se detectó una **desalineación temporal entre los datasets**:

* Datos de calidad del aire → 2026-03-02
* Datos de tráfico → 2026-03-04

Esto provoca que el dataset cruzado contenga valores de tráfico nulos.

Este tipo de problema es **muy común en pipelines de datos reales**, donde diferentes fuentes no siempre están sincronizadas temporalmente.

La detección de este problema se realizó utilizando herramientas de **monitorización de calidad de datos integradas en el pipeline**.


---

# 👨‍💻 Autor

**Víctor Sánchez González**

Proyecto desarrollado como parte de un proceso de aprendizaje en **Data Engineering**, enfocado en construir pipelines de datos similares a los utilizados en entornos profesionales.

