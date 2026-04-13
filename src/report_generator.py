import pandas as pd
from pathlib import Path
from datetime import datetime


class ReportGenerator:
    def __init__(self, output_dir="reports"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def calculate_rate(self, output_count, total_time):
        if total_time == 0 or pd.isna(total_time):
            return 0.0
        return round(output_count / total_time, 2)

    def calculate_target_met(self, current_rate, target_rate):
        if target_rate == 0 or pd.isna(target_rate):
            return 0.0
        return round((current_rate / target_rate) * 100, 2)

    def save_report(self, output_path, sheets):
        with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
            for sheet_name, df in sheets.items():
                df.to_excel(writer, sheet_name=sheet_name, index=False)

    def prepare_individual_results(self, process_results, time_data, process_config):
        individual_frames = []

        for process_name, process_data in process_results.items():
            summary_df = process_data["summary_data"].copy()

            merged_df = summary_df.merge(
                time_data,
                on=["manager_id", "agent_id"],
                how="left"
            )

            merged_df["total_time"] = merged_df["total_time"].fillna(0)
            merged_df["rate"] = merged_df.apply(
                lambda row: self.calculate_rate(row["record_count"], row["total_time"]),
                axis=1
            )

            target_rate = process_config[process_name]["target_rate"]
            merged_df["target_rate"] = target_rate
            merged_df["target_met_percentage"] = merged_df["rate"].apply(
                lambda value: self.calculate_target_met(value, target_rate)
            )

            final_df = merged_df[
                [
                    "process_name",
                    "manager_id",
                    "agent_id",
                    "record_count",
                    "total_time",
                    "rate",
                    "target_rate",
                    "target_met_percentage"
                ]
            ].copy()

            individual_frames.append(final_df)

        if not individual_frames:
            return pd.DataFrame()

        return pd.concat(individual_frames, ignore_index=True)

    def prepare_process_summary(self, process_results, process_config, time_data, group_column):
        summary_rows = []
        group_frames = []

        for process_name, process_data in process_results.items():
            raw_df = process_data["raw_data"].copy()
            summary_df = process_data["summary_data"].copy()

            total_output = int(summary_df["record_count"].sum())

            managers = raw_df["manager_id"].dropna().unique()
            total_time = time_data[time_data["manager_id"].isin(managers)]["total_time"].sum()
            total_time = round(total_time, 2)

            rate = self.calculate_rate(total_output, total_time)
            target_rate = process_config[process_name]["target_rate"]
            target_met = self.calculate_target_met(rate, target_rate)

            row = {
                "process_name": process_name,
                "total_output": total_output,
                "total_time": total_time,
                "rate": rate,
                "target_rate": target_rate,
                "target_met_percentage": target_met
            }

            include_sla = process_config[process_name].get("include_sla", False)
            if include_sla:
                sla_metrics = process_data.get("sla_metrics", {})
                row["sla_percentage"] = sla_metrics.get("sla_percentage", 0.0)
            else:
                row["sla_percentage"] = None

            summary_rows.append(row)

            if group_column in raw_df.columns:
                grouped_output = raw_df.groupby(group_column).agg(
                    record_count=("record_id", "count")
                ).reset_index()

                group_rows = []
                for _, grouped_row in grouped_output.iterrows():
                    group_value = grouped_row[group_column]
                    group_raw = raw_df[raw_df[group_column] == group_value]
                    group_managers = group_raw["manager_id"].dropna().unique()
                    group_time = time_data[
                        time_data["manager_id"].isin(group_managers)
                    ]["total_time"].sum()

                    group_rows.append({
                        "process_name": process_name,
                        group_column: group_value,
                        "record_count": int(grouped_row["record_count"]),
                        "total_time": round(group_time, 2),
                        "rate": self.calculate_rate(grouped_row["record_count"], group_time)
                    })

                group_frames.append(pd.DataFrame(group_rows))

        process_summary_df = pd.DataFrame(summary_rows)
        group_summary_df = (
            pd.concat(group_frames, ignore_index=True)
            if group_frames else pd.DataFrame()
        )

        return process_summary_df, group_summary_df

    def prepare_kpi_summary(self, process_summary_df):
        if process_summary_df.empty:
            return pd.DataFrame()

        total_output = int(process_summary_df["total_output"].sum())
        total_time = round(process_summary_df["total_time"].sum(), 2)
        overall_rate = self.calculate_rate(total_output, total_time)

        available_sla = process_summary_df["sla_percentage"].dropna()
        avg_sla = round(available_sla.mean(), 2) if not available_sla.empty else None

        return pd.DataFrame([
            {"metric": "total_output_all_processes", "value": total_output},
            {"metric": "total_time_all_processes", "value": total_time},
            {"metric": "overall_rate_all_processes", "value": overall_rate},
            {"metric": "average_sla_for_enabled_processes", "value": avg_sla}
        ])

    def generate_individual_report(self, process_results, time_data, process_config):
        individual_df = self.prepare_individual_results(
            process_results,
            time_data,
            process_config
        )

        output_path = self.output_dir / (
            f"individual_results_{datetime.now().strftime('%Y%m%d')}.xlsx"
        )

        self.save_report(output_path, {
            "individual_results": individual_df
        })

        print(f"Saved: {output_path}")
        return individual_df

    def generate_summary_report(self, process_results, process_config, time_data, group_column="node_id"):
        process_summary_df, group_summary_df = self.prepare_process_summary(
            process_results,
            process_config,
            time_data,
            group_column
        )

        kpi_df = self.prepare_kpi_summary(process_summary_df)

        output_path = self.output_dir / (
            f"summary_report_{datetime.now().strftime('%Y%m%d')}.xlsx"
        )

        sheets = {
            "process_summary": process_summary_df,
            "kpi_summary": kpi_df
        }

        if not group_summary_df.empty:
            sheets["group_summary"] = group_summary_df

        self.save_report(output_path, sheets)

        print(f"Saved summary: {output_path}")
        return process_summary_df