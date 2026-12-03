import json

import pytest

from src.config import settings
from src.transformation.transform import transform_data


def make_anime(mal_id, genres):
    return {
        "mal_id": mal_id,
        "title": f"Anime {mal_id}",
        "type": "TV",
        "episodes": 12,
        "status": "Finished Airing",
        "rating": "PG-13",
        "score": 8.0,
        "scored_by": 100,
        "season": "fall",
        "year": 2023,
        "genres": genres,
        "themes": [],
        "studios": [],
        "rank": 1,
        "popularity": 2,
        "members": 300,
        "favorites": 40,
    }


def test_shared_genre_is_stored_once(tmp_path, monkeypatch):
    action = {"mal_id": 1, "name": "Action"}
    page = {"data": [make_anime(10, [action]), make_anime(20, [action])]}

    folder = tmp_path / "2026-01-01"
    folder.mkdir()
    (folder / "page_1.json").write_text(json.dumps(page), encoding="utf-8")
    monkeypatch.setattr(settings, "RAW_DATA_DIR", tmp_path)

    result = transform_data("2026-01-01")

    assert result["genres"] == [action]
    assert len(result["anime_genres"]) == 2


def test_anime_repeated_across_pages_is_stored_once(tmp_path, monkeypatch):
    action = {"mal_id": 1, "name": "Action"}
    page = {"data": [make_anime(10, [action])]}

    folder = tmp_path / "2026-01-01"
    folder.mkdir()
    for name in ("page_1.json", "page_2.json"):
        (folder / name).write_text(json.dumps(page), encoding="utf-8")
    monkeypatch.setattr(settings, "RAW_DATA_DIR", tmp_path)

    result = transform_data("2026-01-01")

    assert len(result["animes"]) == 1
    assert len(result["anime_genres"]) == 1


def test_snapshot_is_dated_with_run_date(tmp_path, monkeypatch):
    page = {"data": [make_anime(10, [])]}

    folder = tmp_path / "2026-01-01"
    folder.mkdir()
    (folder / "page_1.json").write_text(json.dumps(page), encoding="utf-8")
    monkeypatch.setattr(settings, "RAW_DATA_DIR", tmp_path)

    result = transform_data("2026-01-01")

    assert result["anime_snapshots"] == [
        {
            "anime_mal_id": 10,
            "snapshot_date": "2026-01-01",
            "score": 8.0,
            "scored_by": 100,
            "rank": 1,
            "popularity": 2,
            "members": 300,
            "favorites": 40,
        }
    ]


def test_missing_raw_files_raise(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "RAW_DATA_DIR", tmp_path)

    with pytest.raises(FileNotFoundError):
        transform_data("2026-01-01")
