import pandas as pd
from pathlib import Path

HIST_PATH = Path("data/processed/traffic_history.parquet")

def main():
    df = pd.read_parquet(HIST_PATH)

    # Asegura tipos
    df["datetime"] = pd.to_datetime(df["datetime"], errors="coerce")

    before = len(df)

    # Quita filas sin claves
    df = df.dropna(subset=["datetime", "location_id"])

    # Ordena para quedarte con el último valor si hay duplicados
    df = df.sort_values(["location_id", "datetime"])

    # DEDUPE: misma localización y mismo instante
    df = df.drop_duplicates(subset=["location_id", "datetime"], keep="last")

    after = len(df)

    df.to_parquet(HIST_PATH, index=False)

    print(f"[DEDUPE] before={before} after={after} removed={before-after}")
    print("[DEDUPE] min/max datetime:", df["datetime"].min(), df["datetime"].max())

if __name__ == "__main__":
    main()