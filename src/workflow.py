import json
from pathlib import Path
from datetime import datetime
import traceback
import sys

from src.data_processing import DataProcessor
from src.report_generator import ReportGenerator


class AutomationWorkflow:
    def __init__(self, config_file="automation_config.json"):
        self.base_dir = Path(__file__).resolve().parent.parent
        self.config = self.load_config(config_file)
        self.log_entries = []
        self.start_time = datetime.now()

        self.processed_dir = self.base_dir / self.config["output_directories"]["processed_data"]
        self.reports_dir = self.base_dir / self.config["output_directories"]["reports"]
        self.logs_dir = self.base_dir / self.config["output_directories"]["logs"]

        self.processed_dir.mkdir(parents=True, exist_ok=True)
        self.reports_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)

        self.processor = DataProcessor(output_dir=self.processed_dir)
        self.report_generator = ReportGenerator(output_dir=self.reports_dir)

    def load_config(self, config_file):
        config_path = self.base_dir / config_file

        if not config_path.exists():
            default_config = {
                "time_file": "data/time_tracking.csv",
                "output_directories": {
                    "processed_data": "output/processed_data",
                    "reports": "output/reports",
                    "logs": "output/logs"
                },
                "report_settings": {
                    "summary_group_column": "node_id"
                },
                "processes": {
                    "process_1": {
                        "input_file": "data/process_1.csv",
                        "target_rate": 3.5,
                        "include_sla": True
                    },
                    "process_2": {
                        "input_file": "data/process_2.csv",
                        "target_rate": 4.0,
                        "include_sla": False
                    }
                }
            }

            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(default_config, f, indent=4)

            print("=" * 70)
            print("CONFIG FILE CREATED: automation_config.json")
            print("=" * 70)
            print("Update the file if needed, then run the workflow again.")
            print("=" * 70)
            sys.exit(0)

        with open(config_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def log(self, message, level="INFO"):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] [{level}] {message}"
        self.log_entries.append(log_entry)
        print(log_entry)

    def save_logs(self):
        log_file = self.logs_dir / f"automation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        with open(log_file, "w", encoding="utf-8") as f:
            f.write("\n".join(self.log_entries))
            f.write(f"\nTotal execution time: {datetime.now() - self.start_time}")

        self.log(f"Logs saved to {log_file}", "SUCCESS")

    def validate_input_files(self):
        self.log("Validating input files...")

        missing_files = []

        time_file = self.base_dir / self.config["time_file"]
        if not time_file.exists():
            missing_files.append(f"time_file: {time_file}")

        for process_name, process_settings in self.config["processes"].items():
            process_file = self.base_dir / process_settings["input_file"]
            if not process_file.exists():
                missing_files.append(f"{process_name}: {process_file}")

        if missing_files:
            self.log("Missing required files:", "ERROR")
            for item in missing_files:
                self.log(f" - {item}", "ERROR")
            return False

        self.log("All required files found.", "SUCCESS")
        return True

    def run_workflow(self):
        try:
            self.log("Starting automation workflow...")

            if not self.validate_input_files():
                self.save_logs()
                return False

            time_file = self.base_dir / self.config["time_file"]
            time_data = self.processor.process_time_data(time_file)

            process_results = {}

            for process_name, process_settings in self.config["processes"].items():
                input_file = self.base_dir / process_settings["input_file"]

                result = self.processor.process_data(
                    input_file,
                    process_name=process_name
                )

                if process_settings.get("include_sla", False):
                    result["sla_metrics"] = self.processor.calculate_sla(result["raw_data"])

                process_results[process_name] = result

            self.report_generator.generate_individual_report(
                process_results,
                time_data,
                self.config["processes"]
            )

            summary_df = self.report_generator.generate_summary_report(
                process_results,
                self.config["processes"],
                time_data,
                group_column=self.config["report_settings"]["summary_group_column"]
            )

            self.log("Automation workflow complete.", "SUCCESS")
            self.log(f"Processes handled: {len(process_results)}", "INFO")
            self.log(
                f"Total output across all processes: {int(summary_df['total_output'].sum())}",
                "INFO"
            )

            self.save_logs()
            return True

        except Exception as e:
            self.log(f"ERROR: {str(e)}", "ERROR")
            self.log(traceback.format_exc(), "ERROR")
            self.save_logs()
            return False


if __name__ == "__main__":
    workflow = AutomationWorkflow()
    workflow.run_workflow()