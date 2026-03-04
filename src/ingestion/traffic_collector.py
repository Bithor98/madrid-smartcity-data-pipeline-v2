from __future__ import annotations

from pathlib import Path
import pandas as pd
import requests
import xml.etree.ElementTree as ET
from datetime import datetime

from src.utils.paths import DATA_DIR, PROCESSED_DIR
from src.utils.logger import get_logger

logger = get_logger("TRAFFIC_COLLECTOR")

# TODO: pon aquí la URL real del XML de tráfico (la de "Descarga")
TRAFFIC_URL = "https://datos.madrid.es/dataset/202087-0-trafico-intensidad/resource/202087-0-trafico-intensidad/download/202087-0-trafico-intensidad.xml"

RAW_TRAFFIC_DIR = DATA_DIR / "raw" / "traffic_snapshots"
RAW_TRAFFIC_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

OUT_PARQUET = PROCESSED_DIR / "traffic_history.parquet"


def fetch_xml(url: str) -> str:
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    r.encoding = "utf-8"
    return r.text


def save_snapshot(xml_text: str) -> Path:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = RAW_TRAFFIC_DIR / f"traffic_{ts}.xml"
    path.write_text(xml_text, encoding="utf-8")
    return path


def parse_traffic_xml(xml_text: str) -> pd.DataFrame:
    root = ET.fromstring(xml_text)

    fecha_node = root.find(".//fecha_hora")
    fecha_str = fecha_node.text.strip() if fecha_node is not None else None

    rows = []
    for pm in root.findall(".//pm"):
        def get(tag: str):
            node = pm.find(tag)
            return node.text.strip() if node is not None and node.text is not None else None

        rows.append({
            "datetime": fecha_str,
            "location_id": get("idelem"),
            "description": get("descripcion"),
            "access_id": get("accesoAsociado"),
            "intensity": pd.to_numeric(get("intensidad"), errors="coerce"),
            "occupancy": pd.to_numeric(get("ocupacion"), errors="coerce"),
            "load": pd.to_numeric(get("carga"), errors="coerce"),
            "service_level": pd.to_numeric(get("nivelServicio"), errors="coerce"),
            "intensity_saturated": pd.to_numeric(get("intensidadSat"), errors="coerce"),
            "error": get("error"),
            "subarea": get("subarea"),
            "x": pd.to_numeric(get("st_x"), errors="coerce"),
            "y": pd.to_numeric(get("st_y"), errors="coerce"),
        })

    df = pd.DataFrame(rows)
    df["datetime"] = pd.to_datetime(df["datetime"], errors="coerce", dayfirst=True)
    return df


def upsert_history(new_df: pd.DataFrame) -> pd.DataFrame:
    if OUT_PARQUET.exists():
        hist = pd.read_parquet(OUT_PARQUET)
        df = pd.concat([hist, new_df], ignore_index=True)
    else:
        df = new_df.copy()

    # Dedup: misma localización + mismo timestamp
    df = df.drop_duplicates(subset=["datetime", "location_id"], keep="last")
    df = df.sort_values(["datetime", "location_id"]).reset_index(drop=True)
    return df


def run_once():
    logger.info("Fetching traffic XML...")
    xml_text = fetch_xml(TRAFFIC_URL)

    snap_path = save_snapshot(xml_text)
    logger.info(f"Saved snapshot: {snap_path}")

    df_new = parse_traffic_xml(xml_text)
    logger.info(f"Parsed rows: {len(df_new)} | dt: {df_new['datetime'].max()}")

    df_all = upsert_history(df_new)
    df_all.to_parquet(OUT_PARQUET, index=False)

    logger.info(f"History saved: {OUT_PARQUET} | rows: {len(df_all)}")


if __name__ == "__main__":
    run_once()