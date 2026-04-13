# Data Processing Automation

A Python automation project that processes CSV input files, calculates performance metrics, and generates Excel reports.

## Structure

- `src/` - processing and reporting logic
- `data/raw/` - full generated input files
- `data/sample/` - small sample input files for GitHub viewers
- `output/` - generated logs, processed files, and reports
- `automation_config.json` - workflow configuration
- `generate_sample_data.py` - demo data generator

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Run

Generate sample data:

```bash
python generate_sample_data.py
```

Run workflow:

```bash
python src/workflow.py
```

## Output

Generated files are stored in:
- `output/processed_data/`
- `output/reports/`
- `output/logs/`