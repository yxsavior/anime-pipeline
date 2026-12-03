import pytest

from src.config import settings


def test_missing_variables_are_reported(monkeypatch):
    monkeypatch.setattr(settings, "POSTGRES_HOST", None)
    monkeypatch.setattr(settings, "POSTGRES_PASSWORD", "")

    with pytest.raises(RuntimeError, match="POSTGRES_HOST.*POSTGRES_PASSWORD"):
        settings.validate()
