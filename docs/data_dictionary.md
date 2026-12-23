# Data Dictionary

[Versão em português](data_dictionary.pt-BR.md)

This document describes the relational model of the Silver layer, defined in [`sql/schema.sql`](../sql/schema.sql). The Bronze layer preserves the raw JSON responses from the Tenrai API. The Gold layer (analytical SQL queries) is planned and not implemented yet.

- `anime` holds the latest known version of each anime. An anime that leaves the collected ranking stays in the table with its last values.
- `anime_snapshot` holds the daily history of the metrics.

## anime

One row per anime.

| Column      | Type    | Description                                                  |
| ----------- | ------- | ------------------------------------------------------------ |
| `mal_id`    | INTEGER | Unique MyAnimeList identifier. Natural key of the table      |
| `title`     | TEXT    | Primary title of the anime. Required                         |
| `episodes`  | INTEGER | Total number of episodes. Can be null for airing anime       |
| `score`     | NUMERIC(4,2) | Average user rating, from 0 to 10                       |
| `scored_by` | INTEGER | Number of users who rated the anime                          |
| `year`      | INTEGER | Release year, 1960 or later                                  |
| `season`    | TEXT    | Release season (`winter`, `spring`, `summer`, or `fall`)     |
| `type`      | TEXT    | Anime format: `TV`, `Movie`, `OVA`, `ONA`, `Special`, `TV Special`, `Music`, `CM` or `PV`. Required; any other value is rejected by the database |
| `status`    | TEXT    | Airing status (e.g., `Finished Airing`, `Currently Airing`). Required |
| `rating`    | TEXT    | Age rating (e.g., `PG-13 - Teens 13 or older`)               |

## anime_snapshot

One row per anime per collection date. The primary key is (`anime_mal_id`, `snapshot_date`): a second collection on the same day updates the existing row.

| Column          | Type         | Description                                                   |
| --------------- | ------------ | ------------------------------------------------------------- |
| `anime_mal_id`  | INTEGER      | Foreign key referencing `anime.mal_id`                        |
| `snapshot_date` | DATE         | Collection date                                               |
| `score`         | NUMERIC(4,2) | Average user rating on that day                               |
| `scored_by`     | INTEGER      | Number of users who had rated the anime                       |
| `rank`          | INTEGER      | Position in the ranking by score. Can be null (see below)     |
| `popularity`    | INTEGER      | Position in the popularity ranking (1 is the most popular)    |
| `members`       | INTEGER      | Number of users who have the anime in their list              |
| `favorites`     | INTEGER      | Number of users who marked the anime as a favorite            |

`rank` is null for entries that the API returns without a position. In the collection of 2026-12-23 there were 14 of 1000: every `Music`, `PV` and `CM` entry, plus one `OVA`.

## genre

| Column   | Type    | Description                                              |
| -------- | ------- | -------------------------------------------------------- |
| `mal_id` | INTEGER | Unique MyAnimeList identifier. Natural key of the table  |
| `name`   | TEXT    | Genre name                                               |

## theme

| Column   | Type    | Description                                              |
| -------- | ------- | -------------------------------------------------------- |
| `mal_id` | INTEGER | Unique MyAnimeList identifier. Natural key of the table  |
| `name`   | TEXT    | Theme name                                               |

## studio

| Column   | Type    | Description                                              |
| -------- | ------- | -------------------------------------------------------- |
| `mal_id` | INTEGER | Unique MyAnimeList identifier. Natural key of the table. |
| `name`   | TEXT    | Animation studio name                                    |

## Relationship tables

An anime can have many genres, themes and studios, and each of them can belong to many anime. The primary key of each table is the pair of columns. The links of an anime are replaced on every load, so a genre removed at the source is also removed here.

### anime_genre

| Column         | Type    | Description                             |
| -------------- | ------- | --------------------------------------- |
| `anime_mal_id` | INTEGER | Foreign key referencing `anime.mal_id`  |
| `genre_mal_id` | INTEGER | Foreign key referencing `genre.mal_id`  |

### anime_theme

| Column         | Type    | Description                             |
| -------------- | ------- | --------------------------------------- |
| `anime_mal_id` | INTEGER | Foreign key referencing `anime.mal_id`  |
| `theme_mal_id` | INTEGER | Foreign key referencing `theme.mal_id`  |

### anime_studio

| Column          | Type    | Description                              |
| --------------- | ------- | ---------------------------------------- |
| `anime_mal_id`  | INTEGER | Foreign key referencing `anime.mal_id`   |
| `studio_mal_id` | INTEGER | Foreign key referencing `studio.mal_id`  |
