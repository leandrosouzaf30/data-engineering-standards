from desf.core.config import load_config
from desf.resources import standards_file
from desf.validators.documentation import validate_documentation


def test_required_documentation_present(tmp_path) -> None:
    config = load_config(standards_file())

    for filename in config.documentation.required_files:
        path = tmp_path / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# doc\n", encoding="utf-8")

    report = validate_documentation(tmp_path, config)

    assert report.is_valid is True
    assert report.errors == []


def test_missing_required_documentation(tmp_path) -> None:
    config = load_config(standards_file())

    report = validate_documentation(tmp_path, config)

    assert report.is_valid is False

    for filename in config.documentation.required_files:
        assert (
            f"Required documentation missing: {filename}"
            in report.errors
        )
