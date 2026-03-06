from pathlib import Path
import sqlite3

import pandas as pd


def load_parquet_to_sqlite(parquet_path: Path, table_name: str, conn: sqlite3.Connection) -> None:
    """
    Read a parquet file and load it into a SQLite table.
    """
    if not parquet_path.exists():
        raise FileNotFoundError(f"Parquet file not found: {parquet_path}")

    df = pd.read_parquet(parquet_path)
    df.to_sql(table_name, conn, if_exists="replace", index=False)
    print(f"Loaded '{table_name}' with {len(df)} rows.")


def build_sqlite_database() -> Path:
    """
    Load processed datasets into a SQLite database.
    """
    project_root = Path(__file__).resolve().parents[2]

    processed_dir = project_root / "data" / "processed"
    outputs_dir = project_root / "outputs"
    outputs_dir.mkdir(parents=True, exist_ok=True)

    db_path = outputs_dir / "smartcity.db"

    datasets = {
        "air_quality_hourly": processed_dir / "air_quality_hourly.parquet",
        "air_quality_daily": processed_dir / "air_quality_daily.parquet",
        "traffic_history": processed_dir / "traffic_history.parquet",
    }

    with sqlite3.connect(db_path) as conn:
        for table_name, parquet_path in datasets.items():
            load_parquet_to_sqlite(parquet_path, table_name, conn)

    print(f"\nSQLite database created successfully at: {db_path}")
    return db_path


if __name__ == "__main__":
    build_sqlite_database()