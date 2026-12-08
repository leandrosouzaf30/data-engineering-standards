
from pathlib import Path

import yaml


def load_config() -> dict:
    """Load pipeline configuration."""
    config_path = Path(__file__).resolve().parents[2] / "configs" / "config.yaml"

    with config_path.open("r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    if not isinstance(config, dict):
        raise ValueError("Invalid pipeline configuration")

    return config


def run_pipeline() -> None:
    """Execute the data engineering pipeline."""
    config = load_config()

    print(f"Starting pipeline: {config['pipeline']['name']}")
    print("Pipeline execution completed successfully.")


if __name__ == "__main__":
    run_pipeline()
