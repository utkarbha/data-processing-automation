import pandas as pd
from pathlib import Path
from datetime import datetime


class DataProcessor:
    def __init__(self, output_dir="processed_data"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def log(self, message):
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {message}")

    def read_csv_file(self, file_path):
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"Input file not found: {file_path}")
        return pd.read_csv(file_path)

    def validate_columns(self, df, required_columns, file_name):
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            raise ValueError(
                f"Missing columns in {file_name}: {', '.join(missing_columns)}"
            )

    def filter_valid_agents(self, df):
        return df[df["agent_id"].notna() & (df["agent_id"] != "")].copy()

    def save_to_excel(self, raw_df, summary_df, output_path,
                      raw_sheet="filtered_data", summary_sheet="summary"):
        with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
            raw_df.to_excel(writer, sheet_name=raw_sheet, index=False)
            summary_df.to_excel(writer, sheet_name=summary_sheet, index=False)

    def process_data(self, file_path, process_name):
        self.log(f"Processing {process_name}...")

        df = self.read_csv_file(file_path)
        self.validate_columns(
            df,
            ["record_id", "manager_id", "agent_id"],
            file_path
        )

        filtered_df = self.filter_valid_agents(df)

        summary_df = filtered_df.pivot_table(
            index=["manager_id", "agent_id"],
            values="record_id",
            aggfunc="count"
        ).reset_index()

        summary_df.columns = ["manager_id", "agent_id", "record_count"]
        summary_df["process_name"] = process_name

        output_path = self.output_dir / f"{process_name}_processed.xlsx"
        self.save_to_excel(filtered_df, summary_df, output_path)

        self.log(f"Saved {process_name} to {output_path}")
        return {
            "raw_data": filtered_df,
            "summary_data": summary_df
        }

    def process_time_data(self, file_path):
        self.log("Processing time data...")

        df = self.read_csv_file(file_path)
        self.validate_columns(
            df,
            ["manager_id", "agent_id", "activity", "time_hours"],
            file_path
        )

        summary_df = df.pivot_table(
            index=["manager_id", "agent_id"],
            columns="activity",
            values="time_hours",
            aggfunc="sum",
            fill_value=0
        ).reset_index()

        activity_columns = [
            col for col in summary_df.columns
            if col not in ["manager_id", "agent_id"]
        ]

        summary_df["total_time"] = summary_df[activity_columns].sum(axis=1).round(2)
        return summary_df

    def calculate_sla(self, df):
        self.validate_columns(df, ["agent_id", "sla_status"], "sla_input_dataframe")

        filtered_df = self.filter_valid_agents(df)
        total_records = len(filtered_df)
        in_sla_records = len(filtered_df[filtered_df["sla_status"] == "IN"])

        sla_percentage = (
            (in_sla_records / total_records) * 100
            if total_records > 0 else 0
        )

        return {
            "total_records": total_records,
            "in_sla_records": in_sla_records,
            "sla_percentage": round(sla_percentage, 2)
        }