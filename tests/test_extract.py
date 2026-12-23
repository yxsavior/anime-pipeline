import json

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


def make_page(name, has_next_page):
    return {"data": [name], "pagination": {"has_next_page": has_next_page}}


def test_failed_extraction_keeps_previous_files(tmp_path, monkeypatch):
    def fail_on_second_page(page):
        if page == 2:
            raise requests.ConnectionError("API unavailable")
        return make_page("new", True)

    folder = tmp_path / "2026-01-01"
    folder.mkdir()
    old_file = folder / "top_anime_page_1.json"
    old_file.write_text("old", encoding="utf-8")

    monkeypatch.setattr(settings, "RAW_DATA_DIR", tmp_path)
    monkeypatch.setattr(settings, "REQUEST_DELAY", 0)
    monkeypatch.setattr(extract, "get_top_anime", fail_on_second_page)

    with pytest.raises(requests.ConnectionError):
        extract.extract_api_data("2026-01-01")

    assert old_file.read_text(encoding="utf-8") == "old"


def test_new_extraction_replaces_previous_files(tmp_path, monkeypatch):
    folder = tmp_path / "2026-01-01"
    folder.mkdir()
    for number in (1, 2):
        (folder / f"top_anime_page_{number}.json").write_text("old", encoding="utf-8")

    monkeypatch.setattr(settings, "RAW_DATA_DIR", tmp_path)
    monkeypatch.setattr(extract, "get_top_anime", lambda page: make_page("new", False))

    extract.extract_api_data("2026-01-01")

    files = list(folder.iterdir())
    assert [f.name for f in files] == ["top_anime_page_1.json"]
    assert json.loads(files[0].read_text(encoding="utf-8"))["data"] == ["new"]
