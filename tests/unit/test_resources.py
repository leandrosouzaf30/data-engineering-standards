from desf.resources import standards_file, templates_dir


def test_default_standards_file_exists() -> None:
    path = standards_file()

    assert path.is_file()
    assert path.name == "default.yaml"


def test_templates_directory_contains_pipeline_template() -> None:
    path = templates_dir()

    assert path.is_dir()
    assert (path / "python_pipeline").is_dir()
