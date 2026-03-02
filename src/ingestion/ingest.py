import yaml
from pathlib import Path
from src.utils.paths import CONFIG_DIR, RAW_DIR
from src.utils.logger import get_logger

logger = get_logger("INGESTION")

def load_config():
    with open(CONFIG_DIR / "datasets.yml", "r") as f:
        return yaml.safe_load(f)

def ingest():
    config = load_config()
    RAW_DIR.mkdir(exist_ok=True)

    for dataset, meta in config.items():
        filename = meta["filename"]
        file_path = RAW_DIR / filename

        # Placeholder: aquí luego descargaremos o copiaremos el CSV real
        if not file_path.exists():
            file_path.touch()
            logger.info(f"Created raw dataset placeholder: {filename}")
        else:
            logger.info(f"Raw dataset already exists: {filename}")

if __name__ == "__main__":
    ingest()