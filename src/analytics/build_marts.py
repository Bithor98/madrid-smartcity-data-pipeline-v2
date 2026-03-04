import pandas as pd
from src.utils.paths import PROCESSED_DIR, ANALYTICS_DIR
from src.utils.logger import get_logger

logger = get_logger("ANALYTICS")

def build_date_dim(dates: pd.Series) -> pd.DataFrame:
    d = pd.to_datetime(dates, errors="coerce").dropna()
    out = pd.DataFrame({"date": d.dt.date.astype(str)}).drop_duplicates()
    out["year"] = pd.to_datetime(out["date"]).dt.year
    out["month"] = pd.to_datetime(out["date"]).dt.month
    out["day"] = pd.to_datetime(out["date"]).dt.day
    out["day_of_week"] = pd.to_datetime(out["date"]).dt.dayofweek
    out["week"] = pd.to_datetime(out["date"]).dt.isocalendar().week.astype(int)
    out = out.sort_values("date").reset_index(drop=True)
    return out

def write_outputs(prefix: str, fact: pd.DataFrame, dim_date=None, dim_datetime=None, dim_station=None, dim_pollutant=None):
    # Parquet
    fact.to_parquet(ANALYTICS_DIR / f"{prefix}_fact.parquet", index=False)
    fact.to_csv(ANALYTICS_DIR / f"{prefix}_fact.csv", index=False)

    if dim_date is not None:
        dim_date.to_parquet(ANALYTICS_DIR / f"{prefix}_dim_date.parquet", index=False)
        dim_date.to_csv(ANALYTICS_DIR / f"{prefix}_dim_date.csv", index=False)

    if dim_datetime is not None:
        dim_datetime.to_parquet(ANALYTICS_DIR / f"{prefix}_dim_datetime.parquet", index=False)
        dim_datetime.to_csv(ANALYTICS_DIR / f"{prefix}_dim_datetime.csv", index=False)

    if dim_station is not None:
        dim_station.to_parquet(ANALYTICS_DIR / f"{prefix}_dim_station.parquet", index=False)
        dim_station.to_csv(ANALYTICS_DIR / f"{prefix}_dim_station.csv", index=False)

    if dim_pollutant is not None:
        dim_pollutant.to_parquet(ANALYTICS_DIR / f"{prefix}_dim_pollutant.parquet", index=False)
        dim_pollutant.to_csv(ANALYTICS_DIR / f"{prefix}_dim_pollutant.csv", index=False)


def run_build_marts():
    ANALYTICS_DIR.mkdir(exist_ok=True)

    # ---------- DAILY ----------
    daily_path = PROCESSED_DIR / "air_quality_daily.parquet"
    if daily_path.exists():
        df = pd.read_parquet(daily_path)

        # dims
        dim_date = build_date_dim(df["date"])

        dim_station = df[["station_id"]].drop_duplicates().sort_values("station_id").reset_index(drop=True)
        dim_pollutant = (
            df[["pollutant_code"]]
            .drop_duplicates()
            .sort_values("pollutant_code")
            .reset_index(drop=True)
        )

        fact_daily = df.copy()
        fact_daily["value"] = pd.to_numeric(fact_daily["value"], errors="coerce")
        fact_daily["is_valid"] = fact_daily["is_valid"].astype(bool)

        logger.info(f"DAILY rows: {len(fact_daily)} | unique dates: {fact_daily['date'].nunique()}")

        write_outputs(
            prefix="daily_air_quality",
            fact=fact_daily,
            dim_date=dim_date,
            dim_station=dim_station,
            dim_pollutant=dim_pollutant,
        )
    else:
        logger.warning("Daily processed file not found, skipping daily marts")

    # ---------- HOURLY ----------
    hourly_path = PROCESSED_DIR / "air_quality_hourly.parquet"
    if hourly_path.exists():
        dfh = pd.read_parquet(hourly_path)

        # Normaliza nombre de contaminante en hourly
        if "pollutant_code" not in dfh.columns and "magnitud" in dfh.columns:
            dfh = dfh.rename(columns={"magnitud": "pollutant_code"})
            dfh.columns = [c.strip() for c in dfh.columns]
            logger.info(f"Hourly columns: {dfh.columns.tolist()}")

        # dim datetime (timestamp)
        dt = pd.to_datetime(dfh["datetime"], errors="coerce")
        dim_datetime = pd.DataFrame({"datetime": dt}).dropna().drop_duplicates().sort_values("datetime").reset_index(drop=True)
        dim_datetime["date"] = dim_datetime["datetime"].dt.date.astype(str)
        dim_datetime["hour"] = dim_datetime["datetime"].dt.hour

        dim_station_h = dfh[["station_id"]].drop_duplicates().sort_values("station_id").reset_index(drop=True)
        dim_pollutant_h = (
            dfh[["pollutant_code"]]
            .drop_duplicates()
            .sort_values("pollutant_code")
            .reset_index(drop=True)
        )

        fact_hourly = dfh.copy()
        fact_hourly["value"] = pd.to_numeric(fact_hourly["value"], errors="coerce")
        fact_hourly["is_valid"] = fact_hourly["is_valid"].astype(bool)

        logger.info(f"HOURLY rows: {len(fact_hourly)} | unique datetimes: {fact_hourly['datetime'].nunique()}")

        write_outputs(
            prefix="hourly_air_quality",
            fact=fact_hourly,
            dim_datetime=dim_datetime,
            dim_station=dim_station_h,
            dim_pollutant=dim_pollutant_h,
        )
    else:
        logger.warning("Hourly processed file not found, skipping hourly marts")
        
    traffic_hist_path = PROCESSED_DIR / "traffic_history.parquet"
    if traffic_hist_path.exists():
        dft = pd.read_parquet(traffic_hist_path)

        dim_location = (
            dft[["location_id", "description", "x", "y", "subarea"]]
            .drop_duplicates()
            .reset_index(drop=True)
        )

        fact_traffic = (
            dft.groupby(["hour", "location_id"], as_index=False)
            .agg(
                intensity_avg=("intensity", "mean"),
                occupancy_avg=("occupancy", "mean"),
                load_avg=("load", "mean"),
            )
        )

        dim_location.to_parquet(ANALYTICS_DIR / "traffic_dim_location.parquet", index=False)
        fact_traffic.to_parquet(ANALYTICS_DIR / "traffic_fact_hourly.parquet", index=False)

        logger.info(f"TRAFFIC marts rows: {len(fact_traffic)} | locations: {dim_location['location_id'].nunique()}")


if __name__ == "__main__":
    run_build_marts()

traffic_path = PROCESSED_DIR / "traffic.parquet"

if traffic_path.exists():
    dft = pd.read_parquet(traffic_path)

    # dimensión localización
    dim_location = (
        dft[["location_id", "description", "x", "y", "subarea"]]
        .drop_duplicates()
        .reset_index(drop=True)
    )

    # fact tráfico
    fact_traffic = dft[
        [
            "datetime",
            "location_id",
            "intensity",
            "occupancy",
            "load",
            "service_level",
        ]
    ].copy()

    fact_traffic["datetime"] = pd.to_datetime(
        fact_traffic["datetime"], errors="coerce"
    )

    dim_location.to_parquet(
        ANALYTICS_DIR / "traffic_dim_location.parquet", index=False
    )

    fact_traffic.to_parquet(
        ANALYTICS_DIR / "traffic_fact.parquet", index=False
    )

    logger.info(
        f"TRAFFIC rows: {len(fact_traffic)} | locations: {dim_location['location_id'].nunique()}"
    )