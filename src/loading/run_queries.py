from pathlib import Path
import sqlite3
import pandas as pd


def run_queries():
    project_root = Path(__file__).resolve().parents[2]
    db_path = project_root / "outputs" / "smartcity.db"

    conn = sqlite3.connect(db_path)

    queries = {
        "avg_pollution_by_station": """
            SELECT station_id, AVG(value) as avg_pollution
            FROM air_quality_hourly
            GROUP BY station_id
            ORDER BY avg_pollution DESC
        """,

        "traffic_peak_hours": """
            SELECT hour, AVG(intensity) as avg_traffic
            FROM traffic_history
            GROUP BY hour
            ORDER BY avg_traffic DESC
        """,

        "daily_pollution_trend": """
            SELECT date, AVG(value) as avg_pollution
            FROM air_quality_daily
            GROUP BY date
            ORDER BY date
        """
    }

    output_dir = project_root / "data" / "analytics"

    for name, query in queries.items():
        df = pd.read_sql_query(query, conn)

        output_file = output_dir / f"{name}.csv"
        df.to_csv(output_file, index=False)

        print(f"Query '{name}' executed and saved to {output_file}")

    conn.close()


if __name__ == "__main__":
    run_queries()