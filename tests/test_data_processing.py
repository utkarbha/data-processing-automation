from pathlib import Path
import tempfile
import pandas as pd

from src.data_processing import DataProcessor


def test_process_data_creates_excel_and_returns_summary():
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_dir = Path(tmp_dir)
        input_file = tmp_dir / "process_1.csv"
        output_dir = tmp_dir / "processed"

        df = pd.DataFrame({
            "record_id": [1, 2, 3],
            "manager_id": ["mgr_1", "mgr_1", "mgr_2"],
            "agent_id": ["agent_1", "agent_1", "agent_2"],
            "sla_status": ["IN", "OUT", "IN"],
            "node_id": ["node_1", "node_1", "node_2"]
        })
        df.to_csv(input_file, index=False)

        processor = DataProcessor(output_dir=output_dir)
        result = processor.process_data(input_file, "process_1")

        assert isinstance(result, dict) or hasattr(result, "get")
        assert (output_dir / "process_1_processed.xlsx").exists()


def test_process_time_data_adds_total_time():
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_dir = Path(tmp_dir)
        input_file = tmp_dir / "time_tracking.csv"
        output_dir = tmp_dir / "processed"

        df = pd.DataFrame({
            "manager_id": ["mgr_1", "mgr_1"],
            "agent_id": ["agent_1", "agent_1"],
            "activity": ["process_1_work", "process_2_work"],
            "time_hours": [2.5, 3.0]
        })
        df.to_csv(input_file, index=False)

        processor = DataProcessor(output_dir=output_dir)
        result = processor.process_time_data(input_file)

        assert "total_time" in result.columns
        assert result["total_time"].iloc[0] == 5.5


def test_calculate_sla_returns_expected_keys():
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_dir = Path(tmp_dir)
        input_file = tmp_dir / "process_1.csv"
        output_dir = tmp_dir / "processed"

        df = pd.DataFrame({
            "record_id": [1, 2, 3, 4],
            "manager_id": ["mgr_1"] * 4,
            "agent_id": ["agent_1"] * 4,
            "sla_status": ["IN", "OUT", "IN", "IN"],
            "node_id": ["node_1"] * 4
        })
        df.to_csv(input_file, index=False)

        processor = DataProcessor(output_dir=output_dir)
        raw_df = pd.read_csv(input_file)
        sla = processor.calculate_sla(raw_df)

        assert sla["total_records"] == 4
        assert sla["in_sla_records"] == 3
        assert sla["sla_percentage"] == 75.0