import logging
import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


class CreditChurnGlueJob:
    """
    Simula un Job ETL de AWS Glue que normaliza registros financieros/telco,
    calcula métricas de riesgo crediticio y propensión de abandono (Churn).
    """

    def generar_lote_raw(self, n_registros: int = 500, periodo: str = "2026-11") -> pd.DataFrame:
        rng = np.random.default_rng(seed=42)
        segmentos = ["Banca_Consumo", "Banca_Pyme", "Telco_Postpago", "Telco_Fibra"]
        ciudades = ["Bogotá", "Medellín", "Cali", "Barranquilla"]

        df_raw = pd.DataFrame({
            "periodo_corte": periodo,
            "numero_documento": [f"10{rng.integers(10000000, 99999999)}" for _ in range(n_registros)],
            "nombre_completo": [f"Cliente Confidencial {i}" for i in range(n_registros)],
            "telefono_contacto": [f"31{rng.integers(10000000, 99999999)}" for _ in range(n_registros)],
            "segmento": rng.choice(segmentos, size=n_registros),
            "ciudad": rng.choice(ciudades, size=n_registros),
            "antiguedad_meses": rng.integers(1, 96, size=n_registros),
            "dias_mora_max": rng.choice([0, 0, 0, 15, 30, 60, 90, 120], size=n_registros),
            "uso_cupo_pct": np.round(rng.uniform(0.05, 1.0, size=n_registros), 3),
            "tickets_soporte_90d": rng.integers(0, 7, size=n_registros),
            "facturacion_mensual_usd": np.round(rng.uniform(18.0, 450.0, size=n_registros), 2),
        })
        logger.info(f"Lote Raw generado con {len(df_raw)} registros para el período {periodo}.")
        return df_raw

    def ejecutar_transformacion(self, df_anonimizado: pd.DataFrame) -> pd.DataFrame:
        df = df_anonimizado.copy()

        # 1. Categorización de Riesgo Crediticio
        condiciones_riesgo = [
            (df["dias_mora_max"] >= 60) | (df["uso_cupo_pct"] >= 0.90),
            (df["dias_mora_max"].between(15, 59)) | (df["uso_cupo_pct"].between(0.70, 0.89)),
        ]
        df["nivel_riesgo"] = np.select(condiciones_riesgo, ["ALTO", "MEDIO"], default="BAJO")

        # 2. Score Predictivo Heurístico de Propensión de Abandono (Churn Score 0-100)
        score_tickets = np.minimum(df["tickets_soporte_90d"] * 12, 45)
        score_antiguedad = np.where(df["antiguedad_meses"] < 6, 25, np.where(df["antiguedad_meses"] < 18, 12, 5))
        score_mora = np.where(df["dias_mora_max"] >= 30, 30, np.where(df["dias_mora_max"] > 0, 15, 0))

        df["churn_score_pct"] = np.minimum(score_tickets + score_antiguedad + score_mora, 100)
        df["alerta_retencion"] = np.where(df["churn_score_pct"] >= 60, True, False)

        # 3. Valor en Riesgo (Revenue at Risk USD)
        df["revenue_at_risk_usd"] = np.round(
            df["facturacion_mensual_usd"] * (df["churn_score_pct"] / 100.0), 2
        )

        logger.info("Transformación Glue completada: scoring de riesgo y churn calculados.")
        return df
