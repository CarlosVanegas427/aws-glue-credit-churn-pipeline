import logging
from src.pii_masking import PIIComplianceEngine
from src.risk_churn_transformer import CreditChurnGlueJob
from src.s3_lakehouse_sink import S3LakehouseSink

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s"
)


def ejecutar_pipeline_glue():
    glue_job = CreditChurnGlueJob()
    pii_engine = PIIComplianceEngine()
    lakehouse_sink = S3LakehouseSink(base_lakehouse_dir="output/s3_curated_lakehouse")

    # 1. Ingesta desde zona Landing/Raw
    df_raw = glue_job.generar_lote_raw(n_registros=500, periodo="2026-11")

    # 2. Enmascaramiento y Seudonimización PII (Cumplimiento Normativo)
    df_protegido = pii_engine.proteger_dataset(df_raw)

    # 3. Transformación Analítica y Scoring Riesgo / Churn
    df_curated = glue_job.ejecutar_transformacion(df_protegido)

    # 4. Persistencia en Parquet Particionado (estilo S3) y Tabla Resumen Redshift
    lakehouse_sink.escribir_parquet_particionado(df_curated)
    df_resumen = lakehouse_sink.generar_agregado_redshift(df_curated)

    print("\n=== RESUMEN EJECUTIVO GOLD (LISTO PARA AMAZON REDSHIFT / QUICKIGHT / POWER BI) ===")
    print(df_resumen.to_string(index=False))


if __name__ == "__main__":
    ejecutar_pipeline_glue()
