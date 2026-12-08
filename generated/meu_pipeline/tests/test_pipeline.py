
from meu_pipeline.pipeline import load_config


def test_load_config() -> None:
    config = load_config()

    assert config["pipeline"]["name"] == "meu_pipeline"
    assert config["pipeline"]["environment"] == "development"
