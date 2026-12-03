import pytest
import requests

from src.config import settings
from src.ingestion import extract


def test_api_error_is_not_swallowed(tmp_path, monkeypatch):
    def fail(page):
        raise requests.ConnectionError("API unavailable")

    monkeypatch.setattr(settings, "RAW_DATA_DIR", tmp_path)
    monkeypatch.setattr(extract, "get_top_anime", fail)

    with pytest.raises(requests.ConnectionError):
        extract.extract_api_data("2026-01-01")
