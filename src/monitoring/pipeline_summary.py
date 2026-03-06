from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_ANALYTICS = BASE_DIR / "data" / "analytics"
DATA_PROCESSED = BASE_DIR / "data" / "processed"


def summarize():
    print("\n" + "=" * 60)
    print("PIPELINE EXECUTION SUMMARY")
    print("=" * 60)

    files_to_check = {
        "traffic_history": DATA_PROCESSED / "traffic_history.parquet",
        "air_quality_hourly": DATA_PROCESSED / "air_quality_hourly.parquet",
        "air_quality_daily": DATA_PROCESSED / "air_quality_daily.parquet",
        "cross_air_vs_traffic_hourly": DATA_ANALYTICS / "cross_air_vs_traffic_hourly.parquet",
    }

    for name, path in files_to_check.items():
        if path.exists():
            df = pd.read_parquet(path)
            print(f"[OK] {name}: {len(df)} rows")
        else:
            print(f"[MISSING] {name}: file not found")

    cross_path = DATA_ANALYTICS / "cross_air_vs_traffic_hourly.parquet"
    if cross_path.exists():
        cross = pd.read_parquet(cross_path)
        if "traffic_intensity_avg" in cross.columns:
            coverage = cross["traffic_intensity_avg"].notna().mean() * 100
            print(f"[INFO] traffic coverage in cross dataset: {coverage:.2f}%")

    print("=" * 60 + "\n")


if __name__ == "__main__":
    summarize()