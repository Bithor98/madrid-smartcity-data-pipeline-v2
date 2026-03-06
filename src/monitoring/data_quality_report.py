from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_ANALYTICS = BASE_DIR / "data" / "analytics"
DATA_PROCESSED = BASE_DIR / "data" / "processed"
OUTPUTS_DIR = BASE_DIR / "outputs"
OUTPUTS_DIR.mkdir(exist_ok=True)

REPORT_PATH = OUTPUTS_DIR / "data_quality_report.txt"


def section_title(title: str) -> str:
    return f"\n{title}\n" + "-" * len(title) + "\n"


def profile_df(name: str, df: pd.DataFrame) -> str:
    lines = []
    lines.append(section_title(name))
    lines.append(f"rows: {len(df)}")
    lines.append(f"columns: {len(df.columns)}")
    lines.append(f"duplicate_rows: {df.duplicated().sum()}")

    null_pct = (df.isna().mean() * 100).sort_values(ascending=False)
    lines.append("\nnull_percentage_by_column:")
    for col, pct in null_pct.items():
        lines.append(f"  - {col}: {pct:.2f}%")

    if "datetime" in df.columns:
        dt = pd.to_datetime(df["datetime"], errors="coerce")
        lines.append(f"\ndatetime_min: {dt.min()}")
        lines.append(f"datetime_max: {dt.max()}")

    if "hour" in df.columns:
        dt = pd.to_datetime(df["hour"], errors="coerce")
        lines.append(f"\nhour_min: {dt.min()}")
        lines.append(f"hour_max: {dt.max()}")

    return "\n".join(lines)


def main():
    report_parts = []
    report_parts.append("SMART CITY DATA PIPELINE - DATA QUALITY REPORT")
    report_parts.append("=" * 48)

    # traffic history
    traffic_path = DATA_PROCESSED / "traffic_history.parquet"
    if traffic_path.exists():
        traffic = pd.read_parquet(traffic_path)
        report_parts.append(profile_df("TRAFFIC HISTORY", traffic))

    # air quality hourly
    air_hourly_path = DATA_PROCESSED / "air_quality_hourly.parquet"
    if air_hourly_path.exists():
        air_hourly = pd.read_parquet(air_hourly_path)
        report_parts.append(profile_df("AIR QUALITY HOURLY", air_hourly))

    # air quality daily
    air_daily_path = DATA_PROCESSED / "air_quality_daily.parquet"
    if air_daily_path.exists():
        air_daily = pd.read_parquet(air_daily_path)
        report_parts.append(profile_df("AIR QUALITY DAILY", air_daily))

    # cross dataset
    cross_path = DATA_ANALYTICS / "cross_air_vs_traffic_hourly.parquet"
    if cross_path.exists():
        cross = pd.read_parquet(cross_path)
        report_parts.append(profile_df("CROSS AIR VS TRAFFIC HOURLY", cross))

        if "traffic_intensity_avg" in cross.columns:
            coverage = cross["traffic_intensity_avg"].notna().mean() * 100
            report_parts.append(
                f"\ntraffic_coverage_in_cross_dataset: {coverage:.2f}%"
            )

    REPORT_PATH.write_text("\n\n".join(report_parts), encoding="utf-8")
    print(f"Report saved to: {REPORT_PATH}")


if __name__ == "__main__":
    main()