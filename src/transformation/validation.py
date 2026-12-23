import logging
from datetime import date

from src.config import settings

REQUIRED_FIELDS = {
    "animes": "title",
    "genres": "name",
    "themes": "name",
    "studios": "name",
}

# tabela de vínculo: (coluna, tabela referenciada)
RELATIONSHIPS = {
    "anime_genres": ("genre_mal_id", "genres"),
    "anime_themes": ("theme_mal_id", "themes"),
    "anime_studios": ("studio_mal_id", "studios"),
}


def find_missing_fields(records, field):
    return [r for r in records if r.get("mal_id") is None or r.get(field) is None]


def find_duplicates(records):
    seen = set()
    duplicates = []
    for record in records:
        if record["mal_id"] in seen:
            duplicates.append(record)
        seen.add(record["mal_id"])
    return duplicates


def find_broken_links(links, column, anime_ids, related_ids):
    return [
        link
        for link in links
        if link.get("anime_mal_id") not in anime_ids
        or link.get(column) not in related_ids
    ]


def find_invalid_values(animes, field, is_valid):
    return [a for a in animes if a.get(field) is not None and not is_valid(a[field])]


def get_ids(records):
    return {r["mal_id"] for r in records if "mal_id" in r}


def validate(data):
    animes = data.get("animes", [])
    results = {}

    for table, field in REQUIRED_FIELDS.items():
        records = data.get(table, [])
        results[f"required_fields.{table}"] = find_missing_fields(records, field)

    results["duplicates.animes"] = find_duplicates(animes)

    anime_ids = get_ids(animes)
    for table, (column, target) in RELATIONSHIPS.items():
        results[f"relationships.{table}"] = find_broken_links(
            data.get(table, []), column, anime_ids, get_ids(data.get(target, []))
        )

    # permite animes anunciados para o ano que vem
    max_year = date.today().year + 1
    rules = {
        "score": lambda x: 0 <= x <= 10,
        "episodes": lambda x: x >= 0,
        "year": lambda x: 1960 <= x <= max_year,
        "scored_by": lambda x: x >= 0,
    }
    for field, is_valid in rules.items():
        results[f"attributes.{field}"] = find_invalid_values(animes, field, is_valid)

    return results


def check_data(data):
    errors = []

    total = len(data.get("animes", []))
    if total < settings.MIN_ANIMES:
        errors.append(f"volume.animes: {total} (minimum {settings.MIN_ANIMES})")

    for check, invalids in validate(data).items():
        logging.info("%s: %d invalid", check, len(invalids))
        if invalids:
            errors.append(f"{check}: {len(invalids)} (e.g. {invalids[0]})")

    if errors:
        raise ValueError("Data validation failed. " + "; ".join(errors))
