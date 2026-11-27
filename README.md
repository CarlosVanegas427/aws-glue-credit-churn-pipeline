# ☁️ AWS Glue Credit & Churn Pipeline — Lakehouse & PII Compliance

Pipeline de Ingeniería de Datos diseñado bajo arquitectura serverless estilo **AWS Glue & Amazon S3 Lakehouse**, enfocado en el procesamiento de datos financieros y de telecomunicaciones para el cálculo de **Riesgo Crediticio**, **Propensión de Abandono (Churn)** y **Cumplimiento de Protección de Datos Personales (PII / Ley 1581 / Ley 2157)**.

---

## 🏗️ Arquitectura del Pipeline Cloud

~~~mermaid
flowchart LR
    A[(Zona Raw / Landing)] -->|Ingesta Batch| B[PIIComplianceEngine: Hash SHA-256 & Masking]
    B -->|Datos Seudonimizados| C[AWS Glue Job: Scoring Riesgo & Churn]
    C -->|PyArrow| D[(S3 Curated: Parquet Particionado)]
    C -->|Agregación Ejecutiva| E[(Amazon Redshift: Gold Summary)]
    E --> F[Power BI / Looker Studio]
~~~

## 🚀 Características Principales

* **Gobernanza y Privacidad desde el Diseño (`pii_masking.py`):** Implementa seudonimización criptográfica (`SHA-256` con *salt*) sobre documentos de identidad, enmascaramiento parcial de teléfonos y purga de nombres antes de persistir datos analíticos.
* **Motor Analítico de Riesgo y Retención (`risk_churn_transformer.py`):** Clasifica perfiles crediticios (`BAJO`, `MEDIO`, `ALTO`) según mora y utilización de cupo, y calcula un *Churn Score* junto con el indicador financiero **Revenue at Risk (USD)**.
* **Almacenamiento Particionado estilo Hive (`s3_lakehouse_sink.py`):** Exporta los datos curados en formato columnar **Parquet** particionado por `periodo_corte` y `segmento` (optimizado para consultas en **AWS Athena** y comandos `COPY` hacia **Amazon Redshift**).

---

## 🛠️ Instalación y Ejecución Local

~~~bash
# 1. Clonar el repositorio
git clone https://github.com/CarlosVanegas427/aws-glue-credit-churn-pipeline.git
cd aws-glue-credit-churn-pipeline

# 2. Instalar dependencias
# En Windows (usando el lanzador py):
py -m pip install -r requirements.txt

# En Linux / Mac (o Windows con Python en PATH):
# pip install -r requirements.txt

# 3. Ejecutar el Job ETL y generar particiones Parquet
py main.py
~~~

---

## 👨‍💻 Autor

**Carlos Fernando Vanegas Alfonso**  
*Ingeniero de Datos & Especialista en Automatización e Inteligencia Artificial*  
[LinkedIn](https://www.linkedin.com/in/carlos-vanegas-0a2897218/) | [GitHub](https://github.com/CarlosVanegas427)
