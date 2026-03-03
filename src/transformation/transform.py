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



def parse_air_quality_daily_csv(csv_path):
    df = pd.read_csv(csv_path, sep=None, engine="python")
    df.columns = [c.strip().upper() for c in df.columns]

    logger.info(f"Loaded {len(df)} rows from daily air quality CSV")

    required = {"ANO", "MES", "ESTACION", "MAGNITUD"}
    if not required.issubset(df.columns):
        raise ValueError(f"Missing required columns in {csv_path.name}: {required - set(df.columns)}")

    # Detect D01..D31
    day_cols = [c for c in df.columns if c.startswith("D") and c[1:].isdigit()]
    if not day_cols:
        raise ValueError(f"No day columns (D01..D31) found in {csv_path.name}")

    # Map Dxx -> Vxx
    valid_map = {f"D{d:02d}": f"V{d:02d}" for d in range(1, 32)}

    rows = []

    for _, r in df.iterrows():
        ano = int(r["ANO"])
        mes = int(r["MES"])
        station = str(r.get("ESTACION"))
        magnitud = str(r.get("MAGNITUD"))

        for dcol in day_cols:
            day = int(dcol[1:])  # D01 -> 1
            vcol = valid_map.get(dcol)

            value = r.get(dcol, None)
            valid = r.get(vcol, None)

            # Si no hay valor, saltamos
            if pd.isna(value):
                continue

            # Construye fecha (evita días inválidos tipo 31 en febrero)
            try:
                date = datetime(ano, mes, day).date()
            except ValueError:
                continue

            rows.append({
                "station_id": station,
                "pollutant_code": magnitud,
                "date": str(date),
                "value": pd.to_numeric(value, errors="coerce"),
                "is_valid": True if valid == "V" else False
            })

    out = pd.DataFrame(rows).dropna(subset=["value"])
    logger.info(f"Generated {len(out)} daily rows")

    return out

def run_transformation():
    PROCESSED_DIR.mkdir(exist_ok=True)

    for csv_path in RAW_DIR.glob("*.csv"):

        try:
            peek = pd.read_csv(csv_path, sep=None, engine="python", nrows=1)
            cols = [c.strip().upper() for c in peek.columns]
        except Exception as e:
            logger.warning(f"Skipping {csv_path.name}: cannot read ({e})")
            continue

        # HOURLY
        if "H01" in cols:
            logger.info(f"Detected hourly dataset: {csv_path.name}")
            df_hourly = parse_air_quality_csv(csv_path)

            out_path = PROCESSED_DIR / "air_quality_hourly.parquet"
            df_hourly.to_parquet(out_path, index=False)

            logger.info(f"Saved hourly processed: {out_path}")

        # DAILY (formato D01..D31)
        elif "D01" in cols:
            logger.info(f"Detected daily dataset: {csv_path.name}")
            df_daily = parse_air_quality_daily_csv(csv_path)

            out_path = PROCESSED_DIR / "air_quality_daily.parquet"
            df_daily.to_parquet(out_path, index=False)

            logger.info(f"Saved daily processed: {out_path}")

        else:
            logger.info(f"Ignoring CSV not recognized: {csv_path.name}")