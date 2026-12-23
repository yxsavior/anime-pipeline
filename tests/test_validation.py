from datetime import date

import pytest

from src.config import settings
from src.transformation.validation import check_data, validate


def anime(mal_id=1, **fields):
    return {"mal_id": mal_id, "title": "Test", **fields}


def count_invalids(data, group, name):
    return len(validate(data)[f"{group}.{name}"])


@pytest.mark.parametrize(
    ("data", "group", "name"),
    [
        ({"genres": [{"mal_id": 1, "name": None}]}, "required_fields", "genres"),
        ({"animes": [anime(), anime()]}, "duplicates", "animes"),
        (
            {
                "animes": [anime()],
                "anime_genres": [{"anime_mal_id": 1, "genre_mal_id": 99}],
            },
            "relationships",
            "anime_genres",
        ),
        ({"animes": [anime(score=11)]}, "attributes", "score"),
        ({"animes": [anime(episodes=-1)]}, "attributes", "episodes"),
        ({"animes": [anime(scored_by=-1)]}, "attributes", "scored_by"),
    ],
)
def test_invalid_record_is_reported(data, group, name):
    assert count_invalids(data, group, name) == 1


def test_year_limit_follows_current_date():
    next_year = date.today().year + 1
    data = {"animes": [anime(1, year=next_year), anime(2, year=next_year + 1)]}

    assert count_invalids(data, "attributes", "year") == 1


def test_invalid_data_stops_pipeline():
    with pytest.raises(ValueError, match="attributes.score: 1"):
        check_data({"animes": [anime(score=11)]})


@pytest.mark.parametrize(("total", "is_valid"), [(0, False), (1, False), (2, True)])
def test_minimum_volume(monkeypatch, total, is_valid):
    monkeypatch.setattr(settings, "MIN_ANIMES", 2)
    data = {"animes": [anime(number) for number in range(total)]}

    if is_valid:
        check_data(data)
    else:
        with pytest.raises(ValueError, match=f"volume.animes: {total}"):
            check_data(data)
