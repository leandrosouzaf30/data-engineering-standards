from pathlib import Path

from csv_pipeline.pipeline import (
    ProductSummary,
    Sale,
    load_config,
    read_sales,
    run_pipeline,
    summarize_sales,
    write_summary,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_load_config() -> None:
    config = load_config()

    assert config.name == "csv_pipeline"
    assert config.input_path == PROJECT_ROOT / "data" / "sales.csv"
    assert config.output_path == (
        PROJECT_ROOT / "data" / "processed" / "sales_summary.csv"
    )
    assert config.log_level == "INFO"


def test_read_sales() -> None:
    sales = read_sales(PROJECT_ROOT / "data" / "sales.csv")

    assert len(sales) == 5
    assert sales[0] == Sale(
        order_id="1001",
        order_date="2024-01-05",
        product="notebook",
        quantity=2,
        unit_price=2500.0,
    )
    assert sales[0].total == 5000.0


def test_summarize_sales() -> None:
    sales = [
        Sale("1", "2024-01-01", "notebook", 2, 2500.0),
        Sale("2", "2024-01-02", "mouse", 3, 50.0),
        Sale("3", "2024-01-03", "notebook", 1, 2500.0),
    ]

    summary = summarize_sales(sales)

    assert summary == [
        ProductSummary(product="mouse", units=3, revenue=150.0),
        ProductSummary(product="notebook", units=3, revenue=7500.0),
    ]


def test_write_summary(tmp_path: Path) -> None:
    output_path = tmp_path / "processed" / "sales_summary.csv"

    write_summary(
        [ProductSummary(product="notebook", units=2, revenue=5000.0)],
        output_path,
    )

    assert output_path.read_text(encoding="utf-8").splitlines() == [
        "product,units,revenue",
        "notebook,2,5000.00",
    ]


def test_run_pipeline(tmp_path: Path) -> None:
    output_path = tmp_path / "processed" / "sales_summary.csv"
    config_path = tmp_path / "config.yaml"
    config_path.write_text(
        "pipeline:\n"
        '  name: "test_pipeline"\n'
        f'  input: "{(PROJECT_ROOT / "data" / "sales.csv").as_posix()}"\n'
        f'  output: "{output_path.as_posix()}"\n'
        "logging:\n"
        "  level: DEBUG\n",
        encoding="utf-8",
    )

    result = run_pipeline(config_path)

    assert result == output_path
    assert output_path.is_file()
    assert "notebook,3,7500.00" in output_path.read_text(encoding="utf-8")
