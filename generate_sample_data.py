import pandas as pd
import random
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
SAMPLE_DIR = DATA_DIR / "sample"

RAW_DIR.mkdir(parents=True, exist_ok=True)
SAMPLE_DIR.mkdir(parents=True, exist_ok=True)

MANAGERS = ["mgr_1", "mgr_2", "mgr_3"]
AGENTS = ["agent_1", "agent_2", "agent_3", "agent_4"]
NODES = ["node_1", "node_2", "node_3"]
SLA_STATUSES = ["IN", "OUT"]

PROCESS_CONFIG = {
    "process_1": {
        "file_name": "process_1.csv",
        "rows": 120,
        "activity_name": "process_1_work",
        "include_sla": True
    },
    "process_2": {
        "file_name": "process_2.csv",
        "rows": 90,
        "activity_name": "process_2_work",
        "include_sla": False
    },
    "process_3": {
        "file_name": "process_3.csv",
        "rows": 75,
        "activity_name": "process_3_work",
        "include_sla": True
    }
}


def save_full_and_sample(df, file_name):
    df.to_csv(RAW_DIR / file_name, index=False)
    df.head(20).to_csv(SAMPLE_DIR / f"sample_{file_name}", index=False)


def generate_process_data(process_name, file_name, n_rows=100, include_sla=True):
    rows = []

    for i in range(1, n_rows + 1):
        row = {
            "record_id": i,
            "manager_id": random.choice(MANAGERS),
            "agent_id": random.choice(AGENTS),
            "node_id": random.choice(NODES)
        }

        if include_sla:
            row["sla_status"] = random.choice(SLA_STATUSES)

        rows.append(row)

    df = pd.DataFrame(rows)
    save_full_and_sample(df, file_name)
    print(f"Generated {process_name}: {file_name}")


def generate_time_data(file_name, process_config):
    rows = []

    for manager in MANAGERS:
        for agent in AGENTS:
            for _, settings in process_config.items():
                rows.append({
                    "manager_id": manager,
                    "agent_id": agent,
                    "activity": settings["activity_name"],
                    "time_hours": round(random.uniform(1, 8), 2)
                })

    df = pd.DataFrame(rows)
    save_full_and_sample(df, file_name)
    print(f"Generated time data: {file_name}")


if __name__ == "__main__":
    for process_name, settings in PROCESS_CONFIG.items():
        generate_process_data(
            process_name=process_name,
            file_name=settings["file_name"],
            n_rows=settings["rows"],
            include_sla=settings["include_sla"]
        )

    generate_time_data("time_tracking.csv", PROCESS_CONFIG)

    print("\n✅ Sample data generation complete.")