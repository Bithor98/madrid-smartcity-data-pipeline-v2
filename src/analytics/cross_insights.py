import pandas as pd

from src.utils.paths import ANALYTICS_DIR, PROCESSED_DIR
from src.utils.logger import get_logger

logger = get_logger("CROSS")

def run_cross_insights():
    aq_path = PROCESSED_DIR / "air_quality_hourly.parquet"
    tr_path = PROCESSED_DIR / "traffic_history.parquet"

    if not aq_path.exists():
        logger.warning("air_quality_hourly.parquet not found. Skipping cross.")
        return

    if not tr_path.exists():
        logger.warning("traffic_history.parquet not found. Skipping cross.")
        return

    # ---- Load ----
    aq = pd.read_parquet(aq_path).copy()
    tr = pd.read_parquet(tr_path).copy()

    logger.info(f"AQ columns: {aq.columns.tolist()}")
    logger.info(f"TR columns: {tr.columns.tolist()}")

    # Normaliza contaminante si viniera como magnitud
    if "pollutant_code" not in aq.columns and "magnitud" in aq.columns:
        aq = aq.rename(columns={"magnitud": "pollutant_code"})

    # ---- Time handling ----
    aq["datetime"] = pd.to_datetime(aq["datetime"], errors="coerce")
    aq = aq.dropna(subset=["datetime"])
    aq["hour"] = aq["datetime"].dt.floor("h")

    tr["datetime"] = pd.to_datetime(tr["datetime"], errors="coerce")
    tr = tr.dropna(subset=["datetime"])
    tr["hour"] = tr["datetime"].dt.floor("h")

    # ---- Aggregate ----
    tr_hour = (
        tr.groupby("hour", as_index=False)
          .agg(
              traffic_intensity_avg=("intensity", "mean"),
              traffic_occupancy_avg=("occupancy", "mean"),
              traffic_load_avg=("load", "mean"),
              traffic_points=("location_id", "nunique"),
          )
    )

    aq_hour = (
        aq.groupby(["hour", "pollutant_code"], as_index=False)
          .agg(
              pollution_value_avg=("value", "mean"),
              pollution_valid_rate=("is_valid", "mean"),
              stations=("station_id", "nunique"),
          )
    )

    # ---- Join ----
    joined = aq_hour.merge(tr_hour, on="hour", how="left")

    out_parquet = ANALYTICS_DIR / "cross_air_vs_traffic_hourly.parquet"
    out_csv = ANALYTICS_DIR / "cross_air_vs_traffic_hourly.csv"

    joined.to_parquet(out_parquet, index=False)
    joined.to_csv(out_csv, index=False)

    logger.info(f"Cross dataset saved: {out_parquet} | rows: {len(joined)}")

if __name__ == "__main__":
    run_cross_insights()