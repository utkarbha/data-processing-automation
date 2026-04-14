# Data Processing Automation

A config-driven Python automation project that processes CSV input files, calculates performance metrics, and generates Excel reports with automated pytest-based validation.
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

## Testing

Run all tests with:

```bash
pytest
```

## Issues Found and Fixed During Testing

While validating the project with pytest, the following issues were identified and corrected:

1. **Mismatch between test expectations and actual return type**
   - Issue: The initial test expected `process_data()` to return a DataFrame, but the current implementation returns a dictionary containing `raw_data` and `summary_data`.
   - Fix: Updated the test to validate the actual return structure and generated output file.

2. **SLA calculation input mismatch**
   - Issue: The test passed a file path into `calculate_sla()`, but the current implementation expects a DataFrame.
   - Fix: Updated the test to read the CSV into a DataFrame before calling `calculate_sla()`.

3. **Module import error during workflow test**
   - Issue: `workflow.py` used direct imports like `from data_processing import DataProcessor`, which caused `ModuleNotFoundError` during pytest collection.
   - Fix: Updated imports to package-style imports such as `from src.data_processing import DataProcessor`.

4. **Workflow smoke test path assumption**
   - Issue: The test assumed output files would be created in the temporary directory, but `AutomationWorkflow` uses the project root derived from `__file__`.
   - Fix: Updated the test to validate output directories using `workflow.processed_dir`, `workflow.reports_dir`, and `workflow.logs_dir`.

## Testing Status

The project currently includes initial pytest-based unit and smoke tests for:
- data processing
- SLA calculation
- report generation
- workflow execution