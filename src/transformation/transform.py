import pandas as pd
from datetime import datetime

from src.utils.paths import RAW_DIR, PROCESSED_DIR
from src.utils.logger import get_logger

logger = get_logger("TRANSFORMATION")

def parse_air_quality_csv(csv_path):
    df = pd.read_csv(csv_path, sep=None, engine="python")
    df.columns = [c.strip().upper() for c in df.columns]

    id_cols = ["ESTACION", "MAGNITUD", "ANO", "MES", "DIA", "PROVINCIA", "MUNICIPIO", "PUNTO_MUESTREO"]
    hour_cols = [c for c in df.columns if c.startswith("H") and c[1:].isdigit()]
    valid_cols = {f"H{h:02d}": f"V{h:02d}" for h in range(1, 25)}

    rows = []

    for _, r in df.iterrows():
        for h_col in hour_cols:
            h = int(h_col[1:]) - 1
            try:
                dt = datetime(int(r["ANO"]), int(r["MES"]), int(r["DIA"]), h)
            except Exception:
                continue

            rows.append({
                "station_id": r["ESTACION"],
                "magnitud": r["MAGNITUD"],
                "datetime": dt,
                "value": r[h_col],
                "is_valid": r.get(valid_cols[h_col], "N") == "V"
            })

    out_df = pd.DataFrame(rows)
    logger.info(f"Generated {len(out_df)} hourly rows")

    return out_df


def run_transformation():
    PROCESSED_DIR.mkdir(exist_ok=True)

    csv_path = RAW_DIR / "air_quality.csv"
    if not csv_path.exists():
        logger.error("air_quality.csv not found")
        return

    df = parse_air_quality_csv(csv_path)
    out_path = PROCESSED_DIR / "air_quality.parquet"
    df.to_parquet(out_path, index=False)

    logger.info(f"Processed dataset saved to {out_path}")