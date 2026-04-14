from pathlib import Path
import tempfile
import pandas as pd

from src.report_generator import ReportGenerator


def test_generate_individual_report_creates_file_and_columns():
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_dir = Path(tmp_dir)
        output_dir = tmp_dir / "reports"

        process_results = {
            "process_1": {
                "summary_data": pd.DataFrame({
                    "process_name": ["process_1"],
                    "manager_id": ["mgr_1"],
                    "agent_id": ["agent_1"],
                    "record_count": [10]
                }),
                "raw_data": pd.DataFrame({
                    "record_id": [1, 2, 3],
                    "manager_id": ["mgr_1", "mgr_1", "mgr_1"],
                    "agent_id": ["agent_1", "agent_1", "agent_1"],
                    "node_id": ["node_1", "node_1", "node_1"]
                }),
                "sla_metrics": {
                    "total_records": 3,
                    "in_sla_records": 2,
                    "sla_percentage": 66.67
                }
            }
        }

        time_data = pd.DataFrame({
            "manager_id": ["mgr_1"],
            "agent_id": ["agent_1"],
            "total_time": [2.0]
        })

        process_config = {
            "process_1": {
                "target_rate": 3.5,
                "include_sla": True
            }
        }

        generator = ReportGenerator(output_dir=output_dir)
        result = generator.generate_individual_report(
            process_results,
            time_data,
            process_config
        )

        assert not result.empty
        assert "rate" in result.columns
        assert "target_met_percentage" in result.columns

        created_files = list(output_dir.glob("individual_results_*.xlsx"))
        assert len(created_files) == 1