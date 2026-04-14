from pathlib import Path

from src.workflow import AutomationWorkflow


def test_run_workflow_successfully_creates_outputs():
    workflow = AutomationWorkflow(config_file="automation_config.json")
    success = workflow.run_workflow()

    assert success is True
    assert workflow.processed_dir.exists()
    assert workflow.reports_dir.exists()
    assert workflow.logs_dir.exists()

    assert len(list(workflow.processed_dir.glob("*.xlsx"))) >= 2
    assert len(list(workflow.reports_dir.glob("*.xlsx"))) >= 2
    assert len(list(workflow.logs_dir.glob("*.log"))) >= 1