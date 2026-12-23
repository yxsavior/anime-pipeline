import json
from pathlib import Path

from src.config import settings


def read_raw_pages(folder):
    pages = []

    # para na primeira página que faltar
    while (file_path := folder / f"top_anime_page_{len(pages) + 1}.json").exists():
        with open(file_path, encoding="utf-8") as f:
            pages.append(json.load(f))

    if not pages:
        raise FileNotFoundError(f"No raw files found in {folder}")

    has_next_page = pages[-1]["pagination"]["has_next_page"]
    if has_next_page and len(pages) < settings.MAX_PAGES:
        raise ValueError(
            f"Incomplete raw data in {folder}: page {len(pages) + 1} is missing"
        )

    return pages


def transform_data(run_date):

    pages = read_raw_pages(Path(settings.RAW_DATA_DIR) / run_date)

    animes = []
    genres = []
    anime_genres = []
    themes = []
    anime_themes = []
    studios = []
    anime_studios = []
    anime_snapshots = []

    anime_ids = set()
    genre_ids = set()
    theme_ids = set()
    studio_ids = set()

    for page in pages:
        animes_data = page["data"]

        for anime in animes_data:
            anime_id = anime["mal_id"]

            # o ranking pode mudar entre páginas e repetir um anime
            if anime_id in anime_ids:
                continue
            anime_ids.add(anime_id)

            animes.append(
                {
                    "mal_id": anime_id,
                    "title": anime["title"],
                    "type": anime["type"],
                    "episodes": anime["episodes"],
                    "status": anime["status"],
                    "rating": anime["rating"],
                    "score": anime["score"],
                    "scored_by": anime["scored_by"],
                    "season": anime["season"],
                    "year": anime["year"],
                }
            )

            anime_snapshots.append(
                {
                    "anime_mal_id": anime_id,
                    "snapshot_date": run_date,
                    "score": anime["score"],
                    "scored_by": anime["scored_by"],
                    "rank": anime["rank"],
                    "popularity": anime["popularity"],
                    "members": anime["members"],
                    "favorites": anime["favorites"],
                }
            )

            for genre in anime["genres"]:
                genre_id = genre["mal_id"]

                if genre_id not in genre_ids:
                    genres.append({"mal_id": genre_id, "name": genre["name"]})
                    genre_ids.add(genre_id)

                anime_genres.append(
                    {"anime_mal_id": anime_id, "genre_mal_id": genre_id}
                )

            for theme in anime["themes"]:
                theme_id = theme["mal_id"]

                if theme_id not in theme_ids:
                    themes.append({"mal_id": theme_id, "name": theme["name"]})
                    theme_ids.add(theme_id)

                anime_themes.append(
                    {"anime_mal_id": anime_id, "theme_mal_id": theme_id}
                )

            for studio in anime["studios"]:
                studio_id = studio["mal_id"]

                if studio_id not in studio_ids:
                    studios.append({"mal_id": studio_id, "name": studio["name"]})
                    studio_ids.add(studio_id)

                anime_studios.append(
                    {"anime_mal_id": anime_id, "studio_mal_id": studio_id}
                )

    transformed_data = {
        "animes": animes,
        "genres": genres,
        "anime_genres": anime_genres,
        "themes": themes,
        "anime_themes": anime_themes,
        "studios": studios,
        "anime_studios": anime_studios,
        "anime_snapshots": anime_snapshots,
    }

    return transformed_data
