import hashlib
import logging
import pandas as pd

logger = logging.getLogger(__name__)


class PIIComplianceEngine:
    """
    Aplica seudonimización SHA-256 con salt y enmascaramiento parcial sobre datos
    sensibles (PII) antes de su almacenamiento en capas analíticas (Lakehouse),
    alineado con estándares de protección de datos personales (Ley 1581 / Ley 2157).
    """

    def __init__(self, salt_key: str = "PROD_LAKEHOUSE_SALT_2026"):
        self.salt_key = salt_key

    def _hash_identificador(self, valor: str) -> str:
        cadena = f"{self.salt_key}:{str(valor).strip()}"
        return hashlib.sha256(cadena.encode("utf-8")).hexdigest()[:16]

    def _enmascarar_telefono(self, telefono: str) -> str:
        tel = str(telefono).strip()
        if len(tel) <= 4:
            return "****"
        return f"{'*' * (len(tel) - 4)}{tel[-4:]}"

    def proteger_dataset(self, df: pd.DataFrame) -> pd.DataFrame:
        df_seguro = df.copy()

        if "numero_documento" in df_seguro.columns:
            df_seguro["cliente_id_hash"] = df_seguro["numero_documento"].apply(self._hash_identificador)
            df_seguro.drop(columns=["numero_documento"], inplace=True)

        if "nombre_completo" in df_seguro.columns:
            df_seguro.drop(columns=["nombre_completo"], inplace=True)

        if "telefono_contacto" in df_seguro.columns:
            df_seguro["telefono_enmascarado"] = df_seguro["telefono_contacto"].apply(self._enmascarar_telefono)
            df_seguro.drop(columns=["telefono_contacto"], inplace=True)

        logger.info("Anonimización PII completada: columnas sensibles eliminadas o seudonimizadas.")
        return df_seguro
