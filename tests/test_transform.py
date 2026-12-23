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


def save_pages(folder, pages, has_next_page=False):
    folder.mkdir()
    for number, animes in pages.items():
        page = {"data": animes, "pagination": {"has_next_page": has_next_page}}
        file_path = folder / f"top_anime_page_{number}.json"
        file_path.write_text(json.dumps(page), encoding="utf-8")


def test_shared_genre_is_stored_once(tmp_path, monkeypatch):
    action = {"mal_id": 1, "name": "Action"}
    animes = [make_anime(10, [action]), make_anime(20, [action])]
    save_pages(tmp_path / "2026-01-01", {1: animes})
    monkeypatch.setattr(settings, "RAW_DATA_DIR", tmp_path)

    result = transform_data("2026-01-01")

    assert result["genres"] == [action]
    assert len(result["anime_genres"]) == 2


def test_anime_repeated_across_pages_is_stored_once(tmp_path, monkeypatch):
    action = {"mal_id": 1, "name": "Action"}
    animes = [make_anime(10, [action])]
    save_pages(tmp_path / "2026-01-01", {1: animes, 2: animes})
    monkeypatch.setattr(settings, "RAW_DATA_DIR", tmp_path)

    result = transform_data("2026-01-01")

    assert len(result["animes"]) == 1
    assert len(result["anime_genres"]) == 1


def test_snapshot_is_dated_with_run_date(tmp_path, monkeypatch):
    save_pages(tmp_path / "2026-01-01", {1: [make_anime(10, [])]})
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


@pytest.mark.parametrize("saved_pages", [(1, 2), (1, 3)])
def test_incomplete_extraction_raises(tmp_path, monkeypatch, saved_pages):
    pages = {number: [make_anime(number, [])] for number in saved_pages}
    save_pages(tmp_path / "2026-01-01", pages, has_next_page=True)
    monkeypatch.setattr(settings, "RAW_DATA_DIR", tmp_path)
    monkeypatch.setattr(settings, "MAX_PAGES", 3)

    with pytest.raises(ValueError, match="Incomplete raw data"):
        transform_data("2026-01-01")


def test_page_limit_counts_as_complete(tmp_path, monkeypatch):
    pages = {1: [make_anime(10, [])], 2: [make_anime(20, [])]}
    save_pages(tmp_path / "2026-01-01", pages, has_next_page=True)
    monkeypatch.setattr(settings, "RAW_DATA_DIR", tmp_path)
    monkeypatch.setattr(settings, "MAX_PAGES", 2)

    assert len(transform_data("2026-01-01")["animes"]) == 2
