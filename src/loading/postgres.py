import json
from pathlib import Path

import psycopg

from src.config import settings


def read_processed(name, run_date):
    path = Path(settings.PROCESSED_DATA_DIR) / run_date / f"{name}.json"

    with open(path, encoding="utf-8") as f:
        return json.load(f)


def connect():
    return psycopg.connect(settings.database_url)


def insert_genres(conn, genres):
    with conn.cursor() as cur:
        cur.executemany(
            """
            INSERT INTO genre (mal_id, name)
            VALUES (%(mal_id)s, %(name)s)
            ON CONFLICT (mal_id) DO UPDATE SET name = EXCLUDED.name
            """,
            genres,
        )


def insert_themes(conn, themes):
    with conn.cursor() as cur:
        cur.executemany(
            """
            INSERT INTO theme (mal_id, name)
            VALUES (%(mal_id)s, %(name)s)
            ON CONFLICT (mal_id) DO UPDATE SET name = EXCLUDED.name
            """,
            themes,
        )


def insert_studios(conn, studios):
    with conn.cursor() as cur:
        cur.executemany(
            """
            INSERT INTO studio (mal_id, name)
            VALUES (%(mal_id)s, %(name)s)
            ON CONFLICT (mal_id) DO UPDATE SET name = EXCLUDED.name
            """,
            studios,
        )


def insert_animes(conn, animes):
    with conn.cursor() as cur:
        cur.executemany(
            """
            INSERT INTO anime (
                mal_id,
                title,
                type,
                episodes,
                status,
                rating,
                score,
                scored_by,
                season,
                year
            )
            VALUES (
                %(mal_id)s, %(title)s, %(type)s, %(episodes)s, %(status)s,
                %(rating)s, %(score)s, %(scored_by)s, %(season)s, %(year)s
            )
            ON CONFLICT (mal_id) DO UPDATE SET
                title = EXCLUDED.title,
                type = EXCLUDED.type,
                episodes = EXCLUDED.episodes,
                status = EXCLUDED.status,
                rating = EXCLUDED.rating,
                score = EXCLUDED.score,
                scored_by = EXCLUDED.scored_by,
                season = EXCLUDED.season,
                year = EXCLUDED.year
            """,
            animes,
        )


def insert_anime_genres(conn, anime_genres):
    with conn.cursor() as cur:
        cur.executemany(
            """
            INSERT INTO anime_genre (
                anime_mal_id,
                genre_mal_id
            )
            VALUES (%(anime_mal_id)s, %(genre_mal_id)s)
            ON CONFLICT DO NOTHING
            """,
            anime_genres,
        )


def insert_anime_themes(conn, anime_themes):
    with conn.cursor() as cur:
        cur.executemany(
            """
            INSERT INTO anime_theme (
                anime_mal_id,
                theme_mal_id
            )
            VALUES (%(anime_mal_id)s, %(theme_mal_id)s)
            ON CONFLICT DO NOTHING
            """,
            anime_themes,
        )


def insert_anime_studios(conn, anime_studios):
    with conn.cursor() as cur:
        cur.executemany(
            """
            INSERT INTO anime_studio (
                anime_mal_id,
                studio_mal_id
            )
            VALUES (%(anime_mal_id)s, %(studio_mal_id)s)
            ON CONFLICT DO NOTHING
            """,
            anime_studios,
        )


def delete_anime_links(conn, animes):
    ids = [anime["mal_id"] for anime in animes]

    conn.execute("DELETE FROM anime_genre WHERE anime_mal_id = ANY(%s)", (ids,))
    conn.execute("DELETE FROM anime_theme WHERE anime_mal_id = ANY(%s)", (ids,))
    conn.execute("DELETE FROM anime_studio WHERE anime_mal_id = ANY(%s)", (ids,))


def insert_snapshots(conn, snapshots):
    with conn.cursor() as cur:
        cur.executemany(
            """
            INSERT INTO anime_snapshot (
                anime_mal_id, snapshot_date, score, scored_by,
                rank, popularity, members, favorites
            )
            VALUES (
                %(anime_mal_id)s, %(snapshot_date)s, %(score)s, %(scored_by)s,
                %(rank)s, %(popularity)s, %(members)s, %(favorites)s
            )
            ON CONFLICT (anime_mal_id, snapshot_date) DO UPDATE SET
                score = EXCLUDED.score,
                scored_by = EXCLUDED.scored_by,
                rank = EXCLUDED.rank,
                popularity = EXCLUDED.popularity,
                members = EXCLUDED.members,
                favorites = EXCLUDED.favorites
            """,
            snapshots,
        )


def load_data(run_date):
    with connect() as conn:
        insert_genres(conn, read_processed("genres", run_date))
        insert_themes(conn, read_processed("themes", run_date))
        insert_studios(conn, read_processed("studios", run_date))

        animes = read_processed("animes", run_date)
        insert_animes(conn, animes)
        delete_anime_links(conn, animes)

        insert_anime_genres(conn, read_processed("anime_genres", run_date))
        insert_anime_themes(conn, read_processed("anime_themes", run_date))
        insert_anime_studios(conn, read_processed("anime_studios", run_date))

        insert_snapshots(conn, read_processed("anime_snapshots", run_date))
