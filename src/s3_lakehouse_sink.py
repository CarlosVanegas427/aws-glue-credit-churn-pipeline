import os
import logging
import pandas as pd

logger = logging.getLogger(__name__)


class S3LakehouseSink:
    """
    Simula la escritura en zona Curated/Gold de Amazon S3 mediante formato
    columnar Parquet particionado por período y segmento, generando además
    una tabla agregada lista para carga COPY en Amazon Redshift.
    """

    def __init__(self, base_lakehouse_dir: str = "output/s3_curated_lakehouse"):
        self.base_dir = base_lakehouse_dir
        os.makedirs(self.base_dir, exist_ok=True)

    def escribir_parquet_particionado(self, df: pd.DataFrame):
        if df.empty:
            logger.warning("DataFrame vacío; no se escribieron particiones.")
            return

        # Escritura particionada estilo Hive (periodo_corte=YYYY-MM/segmento=...)
        df.to_parquet(
            self.base_dir,
            engine="pyarrow",
            partition_cols=["periodo_corte", "segmento"],
            index=False
        )
        logger.info(f"Datos persistidos en formato Parquet particionado en: {self.base_dir}")

    def generar_agregado_redshift(self, df: pd.DataFrame) -> pd.DataFrame:
        resumen = (
            df.groupby(["periodo_corte", "segmento", "nivel_riesgo"], as_index=False)
            .agg(
                total_clientes=("cliente_id_hash", "count"),
                clientes_alerta_churn=("alerta_retencion", "sum"),
                churn_score_promedio=("churn_score_pct", "mean"),
                facturacion_total_usd=("facturacion_mensual_usd", "sum"),
                revenue_en_riesgo_usd=("revenue_at_risk_usd", "sum"),
            )
        )
        resumen["churn_score_promedio"] = resumen["churn_score_promedio"].round(2)
        resumen["facturacion_total_usd"] = resumen["facturacion_total_usd"].round(2)
        resumen["revenue_en_riesgo_usd"] = resumen["revenue_en_riesgo_usd"].round(2)

        csv_gold_path = os.path.join("output", "redshift_gold_risk_churn_summary.csv")
        resumen.to_csv(csv_gold_path, index=False, encoding="utf-8-sig")
        logger.info(f"Tabla resumen lista para Redshift exportada en: {csv_gold_path}")
        return resumen
