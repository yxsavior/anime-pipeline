from contextlib import nullcontext

import pytest

from src.loading import postgres
from src.loading.postgres import connect, insert_animes, insert_snapshots


def make_row(score):
    # mal_id negativo: não colide com dados reais
    return {
        "mal_id": -1,
        "title": "Test",
        "type": "TV",
        "episodes": 12,
        "status": "Finished Airing",
        "rating": None,
        "score": score,
        "scored_by": 100,
        "season": None,
        "year": None,
    }


@pytest.mark.integration
def test_existing_anime_is_updated():
    with connect() as conn:
        try:
            insert_animes(conn, [make_row(7.0)])
            insert_animes(conn, [make_row(9.0)])

            query = "SELECT score FROM anime WHERE mal_id = -1"
            score = conn.execute(query).fetchone()[0]

            assert score == 9
        finally:
            conn.rollback()


@pytest.mark.integration
def test_removed_genre_link_is_deleted(monkeypatch):
    data = {
        "genres": [{"mal_id": -1, "name": "A"}, {"mal_id": -2, "name": "B"}],
        "themes": [],
        "studios": [],
        "animes": [make_row(7.0)],
        "anime_genres": [
            {"anime_mal_id": -1, "genre_mal_id": -1},
            {"anime_mal_id": -1, "genre_mal_id": -2},
        ],
        "anime_themes": [],
        "anime_studios": [],
        "anime_snapshots": [],
    }
    monkeypatch.setattr(postgres, "read_processed", lambda name, run_date: data[name])

    with connect() as conn:
        monkeypatch.setattr(postgres, "connect", lambda: nullcontext(conn))
        try:
            postgres.load_data("2026-01-01")
            data["anime_genres"] = data["anime_genres"][:1]
            postgres.load_data("2026-01-01")

            query = "SELECT genre_mal_id FROM anime_genre WHERE anime_mal_id = -1"
            assert conn.execute(query).fetchall() == [(-1,)]
        finally:
            conn.rollback()


def make_snapshot(snapshot_date, score):
    return {
        "anime_mal_id": -1,
        "snapshot_date": snapshot_date,
        "score": score,
        "scored_by": 100,
        "rank": 1,
        "popularity": 2,
        "members": 300,
        "favorites": 40,
    }


@pytest.mark.integration
def test_snapshot_keeps_one_row_per_date():
    with connect() as conn:
        try:
            insert_animes(conn, [make_row(7.0)])
            insert_snapshots(conn, [make_snapshot("2026-01-01", 7.0)])
            insert_snapshots(conn, [make_snapshot("2026-01-01", 8.0)])
            insert_snapshots(conn, [make_snapshot("2026-01-02", 9.0)])

            query = (
                "SELECT score FROM anime_snapshot "
                "WHERE anime_mal_id = -1 ORDER BY snapshot_date"
            )
            assert conn.execute(query).fetchall() == [(8,), (9,)]
        finally:
            conn.rollback()


@pytest.mark.integration
def test_old_date_does_not_overwrite_newer_data(monkeypatch):
    def make_data(snapshot_date, score, genre_id):
        return {
            "genres": [{"mal_id": -1, "name": "A"}, {"mal_id": -2, "name": "B"}],
            "themes": [],
            "studios": [],
            "animes": [make_row(score)],
            "anime_genres": [{"anime_mal_id": -1, "genre_mal_id": genre_id}],
            "anime_themes": [],
            "anime_studios": [],
            "anime_snapshots": [make_snapshot(snapshot_date, score)],
        }

    days = {
        "2026-01-01": make_data("2026-01-01", 7.0, -1),
        "2026-01-02": make_data("2026-01-02", 9.0, -2),
    }
    # só existe no dia antigo: deve ser carregado normalmente
    old = days["2026-01-01"]
    old["animes"].append({**make_row(5.0), "mal_id": -2})
    old["anime_genres"].append({"anime_mal_id": -2, "genre_mal_id": -1})
    old["anime_snapshots"].append(
        {**make_snapshot("2026-01-01", 5.0), "anime_mal_id": -2}
    )

    monkeypatch.setattr(
        postgres, "read_processed", lambda name, run_date: days[run_date][name]
    )

    with connect() as conn:
        monkeypatch.setattr(postgres, "connect", lambda: nullcontext(conn))
        try:
            postgres.load_data("2026-01-02")
            postgres.load_data("2026-01-01")

            query = "SELECT mal_id, score FROM anime WHERE mal_id < 0 ORDER BY mal_id"
            assert conn.execute(query).fetchall() == [(-2, 5), (-1, 9)]

            query = (
                "SELECT anime_mal_id, genre_mal_id FROM anime_genre "
                "WHERE anime_mal_id < 0 ORDER BY anime_mal_id"
            )
            assert conn.execute(query).fetchall() == [(-2, -1), (-1, -2)]

            query = (
                "SELECT score FROM anime_snapshot "
                "WHERE anime_mal_id = -1 ORDER BY snapshot_date"
            )
            assert conn.execute(query).fetchall() == [(7,), (9,)]
        finally:
            conn.rollback()
