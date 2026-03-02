import pandas as pd
from src.utils.paths import RAW_DIR, VALIDATED_DIR
from src.utils.logger import get_logger
from pandas.errors import EmptyDataError

logger = get_logger("VALIDATION")

REQUIRED_COLUMNS = {
    "air_quality.csv": [
        "station_id",
        "station_name",
        "pollutant",
        "value",
        "unit",
        "datetime",
    ],
    "traffic.csv": [
        "location_id",
        "location_name",
        "intensity",
        "occupancy",
        "datetime",
    ],
}

def validate_file(file_path):
    filename = file_path.name

    # 1. File size check
    if file_path.stat().st_size == 0:
        logger.warning(f"{filename} is empty. Skipping validation.")
        return None

    try:
        df = pd.read_csv(file_path)
    except EmptyDataError:
        logger.warning(f"{filename} has no columns. Skipping validation.")
        return None

    logger.info(f"Validating {filename} with {len(df)} rows")

def run_validation():
    VALIDATED_DIR.mkdir(exist_ok=True)

    for file in RAW_DIR.glob("*.csv"):
        validated_df = validate_file(file)
        if validated_df is not None:
            output_path = VALIDATED_DIR / file.name
            validated_df.to_csv(output_path, index=False)
            logger.info(f"Validated dataset saved: {output_path}")

if __name__ == "__main__":
    run_validation()