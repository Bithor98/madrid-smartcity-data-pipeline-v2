import pandas as pd

from src.utils.paths import PROCESSED_DIR, ANALYTICS_DIR
from src.utils.logger import get_logger

logger = get_logger("ANALYTICS")

def build_datetime_dim(df: pd.DataFrame) -> pd.DataFrame:
    dt = pd.to_datetime(df["datetime"], errors="coerce")
    out = pd.DataFrame({"datetime": dt}).dropna()

    out["date"] = out["datetime"].dt.date.astype(str)
    out["year"] = out["datetime"].dt.year
    out["month"] = out["datetime"].dt.month
    out["day"] = out["datetime"].dt.day
    out["hour"] = out["datetime"].dt.hour
    out["day_of_week"] = out["datetime"].dt.dayofweek
    out["week"] = out["datetime"].dt.isocalendar().week.astype(int)

    out = (
        out.drop_duplicates(subset=["datetime"])
           .sort_values("datetime")
           .reset_index(drop=True)
    )

    logger.info(f"Unique datetimes in fact: {df['datetime'].nunique()}")

    return out

def run_build_marts():
    ANALYTICS_DIR.mkdir(exist_ok=True)

    src_path = PROCESSED_DIR / "air_quality.parquet"
    if not src_path.exists():
        logger.error("Processed file not found: air_quality.parquet")
        return

    df = pd.read_parquet(src_path)

    # Normaliza columnas si quedaron del parse
    df["station_id"] = df["station_id"].astype(str)
    df["magnitud"] = df["magnitud"].astype(str)

    # Dimensiones
    dim_datetime = build_datetime_dim(df)

    dim_station = (
        df[["station_id"]]
        .drop_duplicates()
        .sort_values("station_id")
        .reset_index(drop=True)
    )

    dim_pollutant = (
        df[["magnitud"]]
        .drop_duplicates()
        .sort_values("magnitud")
        .reset_index(drop=True)
        .rename(columns={"magnitud": "pollutant_code"})
    )

    # Fact
    fact = df.rename(columns={"magnitud": "pollutant_code"}).copy()

    # Tipado/limpieza mínima
    fact["value"] = pd.to_numeric(fact["value"], errors="coerce")
    fact["is_valid"] = fact["is_valid"].astype(bool)

    # Guardar Parquet
    dim_datetime.to_parquet(ANALYTICS_DIR / "dim_datetime.parquet", index=False)
    dim_station.to_parquet(ANALYTICS_DIR / "dim_station.parquet", index=False)
    dim_pollutant.to_parquet(ANALYTICS_DIR / "dim_pollutant.parquet", index=False)
    fact.to_parquet(ANALYTICS_DIR / "fact_air_quality_hourly.parquet", index=False)

    # Guardar CSV para Power BI
    dim_datetime.to_csv(ANALYTICS_DIR / "dim_datetime.csv", index=False)
    dim_station.to_csv(ANALYTICS_DIR / "dim_station.csv", index=False)
    dim_pollutant.to_csv(ANALYTICS_DIR / "dim_pollutant.csv", index=False)
    fact.to_csv(ANALYTICS_DIR / "fact_air_quality_hourly.csv", index=False)

    logger.info("Analytics marts generated in data/analytics/")
    logger.info(f"Rows - fact: {len(fact)}, dim_datetime: {len(dim_datetime)}")


if __name__ == "__main__":
    run_build_marts()