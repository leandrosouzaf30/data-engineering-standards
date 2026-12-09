import os
import shutil
import subprocess
import sys
from pathlib import Path

from desf.core.config import load_config
from desf.resources import standards_file
from desf.validators.project import validate_project

EXAMPLE_PATH = (
    Path(__file__).resolve().parents[2] / "examples" / "csv_pipeline"
)


def test_csv_pipeline_example_is_compliant() -> None:
    config = load_config(standards_file())

    report = validate_project(EXAMPLE_PATH, config)

    assert report.errors == []


def test_csv_pipeline_example_runs(tmp_path: Path) -> None:
    project_path = tmp_path / "csv_pipeline"
    shutil.copytree(
        EXAMPLE_PATH,
        project_path,
        ignore=shutil.ignore_patterns(
            ".venv",
            "__pycache__",
            ".pytest_cache",
            ".mypy_cache",
            ".ruff_cache",
            "processed",
        ),
    )

    environment = os.environ.copy()
    environment["PYTHONPATH"] = str(project_path / "src")

    result = subprocess.run(
        [sys.executable, "-m", "csv_pipeline.pipeline"],
        cwd=project_path,
        env=environment,
        capture_output=True,
        text=True,
        check=False,
    )

    output_path = project_path / "data" / "processed" / "sales_summary.csv"

    assert result.returncode == 0, result.stderr
    assert "Records processed: 5" in result.stdout
    assert output_path.is_file()
    assert "notebook,3,7500.00" in output_path.read_text(encoding="utf-8")
