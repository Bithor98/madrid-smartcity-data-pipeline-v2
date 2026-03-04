from src.ingestion.ingest import ingest
from src.validation.validate import run_validation
from src.transformation.transform import run_transformation
from src.analytics.build_marts import run_build_marts
from src.transformation.traffic_xml import run_traffic_transformation
from src.analytics.cross_insights import run_cross_insights

if __name__ == "__main__":
    ingest()
    run_validation()
    run_transformation()
    run_traffic_transformation()
    run_build_marts()
    run_cross_insights()