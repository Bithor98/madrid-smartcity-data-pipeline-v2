from src.ingestion.ingest import ingest
from src.validation.validate import run_validation

if __name__ == "__main__":
    ingest()
    run_validation()