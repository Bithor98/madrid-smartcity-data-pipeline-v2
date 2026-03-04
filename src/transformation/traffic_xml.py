import pandas as pd
import xml.etree.ElementTree as ET

from src.utils.paths import RAW_DIR, PROCESSED_DIR
from src.utils.logger import get_logger

logger = get_logger("TRAFFIC_XML")

def parse_traffic_xml(xml_path):
    # Leer como texto para evitar líos de encoding/BOM
    raw = xml_path.read_text(encoding="utf-8", errors="ignore").lstrip()

    root = ET.fromstring(raw)

    # fecha global
    fecha_hora = root.findtext("fecha_hora")
    dt = pd.to_datetime(fecha_hora, dayfirst=True, errors="coerce")

    rows = []
    for pm in root.findall("pm"):
        rows.append({
            "datetime": dt,
            "location_id": pm.findtext("idelem"),
            "description": pm.findtext("descripcion"),
            "access_id": pm.findtext("accesoAsociado"),
            "intensity": pm.findtext("intensidad"),
            "occupancy": pm.findtext("ocupacion"),
            "load": pm.findtext("carga"),
            "service_level": pm.findtext("nivelServicio"),
            "intensity_saturated": pm.findtext("intensidadSat"),
            "error": pm.findtext("error"),
            "subarea": pm.findtext("subarea"),
            "x": pm.findtext("st_x"),
            "y": pm.findtext("st_y"),
        })

    df = pd.DataFrame(rows)

    # Tipado numérico (robusto)
    num_cols = ["intensity", "occupancy", "load", "service_level", "intensity_saturated", "x", "y"]
    for c in num_cols:
        df[c] = pd.to_numeric(df[c], errors="coerce")

    df["location_id"] = df["location_id"].astype(str)

    logger.info(f"Parsed traffic XML rows: {len(df)} | datetime: {dt}")

    return df

def run_traffic_transformation():
    PROCESSED_DIR.mkdir(exist_ok=True)
    xml_path = RAW_DIR / "traffic.xml"

    if not xml_path.exists():
        logger.warning("traffic.xml not found, skipping traffic transformation")
        return

    df = parse_traffic_xml(xml_path)
    out_path = PROCESSED_DIR / "traffic_history.parquet"

    out_path = PROCESSED_DIR / "traffic_history.parquet"

    if out_path.exists():
        old = pd.read_parquet(out_path)
        df = pd.concat([old, df], ignore_index=True)

    df.drop_duplicates(subset=["datetime", "location_id"], inplace=True)

    out_path = PROCESSED_DIR / "traffic_history.parquet"

    # append histórico
    if out_path.exists():
        old = pd.read_parquet(out_path)
        df = pd.concat([old, df], ignore_index=True)

    # limpieza + features
    df["datetime"] = pd.to_datetime(df["datetime"], errors="coerce")
    df = df.dropna(subset=["datetime"])
    df["hour"] = df["datetime"].dt.floor("h")

    df.drop_duplicates(subset=["datetime", "location_id"], inplace=True)

    df.to_parquet(out_path, index=False)
    logger.info(f"Saved traffic history: {out_path} | rows: {len(df)}")

if __name__ == "__main__":
    run_traffic_transformation()