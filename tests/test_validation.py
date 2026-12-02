from datetime import date

from src.transformation.validation import validate


def test_year_limit_follows_current_date():
    next_year = date.today().year + 1
    data = {
        "animes": [
            {"mal_id": 1, "title": "Announced", "year": next_year},
            {"mal_id": 2, "title": "Too far", "year": next_year + 1},
        ]
    }

    invalids = validate(data)["attributes"]["year"]["invalids"]

    assert [anime["mal_id"] for anime in invalids] == [2]
