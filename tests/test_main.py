import pytest

from src import main as pipeline
from src.main import parse_args


def test_past_date_requires_skip_extract():
    with pytest.raises(SystemExit):
        parse_args(["--date", "2020-01-01"])


def test_past_date_can_be_reprocessed():
    args = parse_args(["--date", "2020-01-01", "--skip-extract"])

    assert args.date.isoformat() == "2020-01-01"


def test_skip_extract_does_not_call_api(monkeypatch):
    def forbidden(run_date):
        raise AssertionError("extraction should be skipped")

    argv = ["main", "--date", "2020-01-01", "--skip-extract"]
    monkeypatch.setattr("sys.argv", argv)
    monkeypatch.setattr(pipeline.settings, "validate", lambda: None)
    monkeypatch.setattr(pipeline, "extract_api_data", forbidden)
    for name in ("print_validation_report", "save_validated_data", "load_data"):
        monkeypatch.setattr(pipeline, name, lambda *args: None)
    monkeypatch.setattr(pipeline, "transform_data", lambda run_date: {})

    pipeline.main()
