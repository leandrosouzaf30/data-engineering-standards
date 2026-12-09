"""Read sales from a CSV file and write an aggregated summary."""

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class Sale:
    """A single sales record read from the input CSV."""

    order_id: str
    order_date: str
    product: str
    quantity: int
    unit_price: float

    @property
    def total(self) -> float:
        """Return the total value of the sale."""
        return round(self.quantity * self.unit_price, 2)


@dataclass(frozen=True)
class ProductSummary:
    """Aggregated sales for a single product."""

    product: str
    units: int
    revenue: float


@dataclass(frozen=True)
class PipelineConfig:
    """Resolved pipeline configuration."""

    name: str
    input_path: Path
    output_path: Path
    log_level: str


def project_root() -> Path:
    """Return the example project root directory."""
    return Path(__file__).resolve().parents[2]


def load_config(config_path: Path | None = None) -> PipelineConfig:
    """Load and validate the pipeline configuration."""
    path = config_path or project_root() / "configs" / "config.yaml"

    with path.open("r", encoding="utf-8") as file:
        data: Any = yaml.safe_load(file)

    if not isinstance(data, dict):
        raise TypeError("Invalid pipeline configuration")

    pipeline = data.get("pipeline")

    if not isinstance(pipeline, dict):
        raise TypeError("Missing pipeline configuration")

    name = pipeline.get("name")
    input_file = pipeline.get("input")
    output_file = pipeline.get("output")

    if not isinstance(name, str) or not name:
        raise TypeError("Invalid pipeline name")

    if not isinstance(input_file, str) or not input_file:
        raise TypeError("Invalid pipeline input path")

    if not isinstance(output_file, str) or not output_file:
        raise TypeError("Invalid pipeline output path")

    log_level = "INFO"
    logging_config = data.get("logging")

    if isinstance(logging_config, dict):
        configured_level = logging_config.get("level")

        if isinstance(configured_level, str) and configured_level:
            log_level = configured_level

    root = project_root()

    return PipelineConfig(
        name=name,
        input_path=root / input_file,
        output_path=root / output_file,
        log_level=log_level,
    )


def read_sales(csv_path: Path) -> list[Sale]:
    """Read sales from a CSV file."""
    sales: list[Sale] = []

    with csv_path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            sales.append(
                Sale(
                    order_id=str(row["order_id"]),
                    order_date=str(row["order_date"]),
                    product=str(row["product"]),
                    quantity=int(str(row["quantity"])),
                    unit_price=float(str(row["unit_price"])),
                )
            )

    return sales


def summarize_sales(sales: list[Sale]) -> list[ProductSummary]:
    """Aggregate units and revenue by product."""
    totals: dict[str, tuple[int, float]] = {}

    for sale in sales:
        units, revenue = totals.get(sale.product, (0, 0.0))
        totals[sale.product] = (units + sale.quantity, revenue + sale.total)

    return [
        ProductSummary(
            product=product,
            units=units,
            revenue=round(revenue, 2),
        )
        for product, (units, revenue) in sorted(totals.items())
    ]


def write_summary(summary: list[ProductSummary], output_path: Path) -> None:
    """Write the aggregated summary to a CSV file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["product", "units", "revenue"])

        for item in summary:
            writer.writerow([item.product, item.units, f"{item.revenue:.2f}"])


def run_pipeline(config_path: Path | None = None) -> Path:
    """Execute the pipeline and return the summary path."""
    config = load_config(config_path)
    sales = read_sales(config.input_path)
    summary = summarize_sales(sales)
    write_summary(summary, config.output_path)

    print(f"[{config.log_level}] Pipeline: {config.name}")
    print(f"[{config.log_level}] Records processed: {len(sales)}")
    print(f"[{config.log_level}] Summary written to: {config.output_path}")

    return config.output_path


if __name__ == "__main__":
    run_pipeline()
