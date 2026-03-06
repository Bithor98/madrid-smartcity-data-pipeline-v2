from src.ingestion.ingest import ingest
from src.validation.validate import run_validation
from src.transformation.transform import run_transformation
from src.analytics.build_marts import run_build_marts
from src.transformation.traffic_xml import run_traffic_transformation
from src.analytics.cross_insights import run_cross_insights
from src.monitoring.data_quality_report import main as run_data_quality_report
from src.monitoring.pipeline_summary import summarize as run_pipeline_summary

if __name__ == "__main__":
    ingest()
    run_validation()
    run_transformation()
    run_traffic_transformation()
    run_build_marts()
    run_cross_insights()
    run_data_quality_report()
    run_pipeline_summary()