# Source Analysis

[Versão em português](source_analysis.pt-BR.md)

## Data Source

**API:** Tenrai API, which serves MyAnimeList data

**Base URL:**
https://api.tenrai.org/v1

## Source Change: Jikan to Tenrai

The project started with the Jikan API (`https://api.jikan.moe/v4`). After several days of failed extractions, an issue on GitHub indicated that Jikan had been abandoned and recommended Tenrai.

The exploration in [`notebooks/api_exploration.ipynb`](../notebooks/api_exploration.ipynb) was redone with Tenrai on 2026-12-23.

## Why This Source?

- Public and free API.
- No authentication required.
- Returns data in JSON format.
- Supports pagination.
- Provides multiple related entities.
- Suitable for demonstrating data ingestion, transformation, relational modeling, and database loading.

## Endpoint

**GET /top/anime**

This endpoint returns a paginated list of the highest-ranked anime on MyAnimeList.

It was selected because it provides all entities required for the MVP in a single response:

- Anime
- Genres
- Studios
- Themes

This avoids performing thousands of individual requests to `/anime/{id}`.

## Response Structure

Each response contains two main sections:

- **data**: list of anime returned for the current page.
- **pagination**: metadata required to retrieve the remaining pages.

## Pagination

Each page has 25 anime. The pipeline continues requesting pages while:

`pagination.has_next_page == true`

It stops at 40 pages (`MAX_PAGES`), about 1000 anime. The full ranking is much larger: 1240 pages and 30990 entries on 2026-12-23.

The files are written only after all pages have been downloaded. When reading them, the pipeline rejects a collection with missing pages.

The ranking can change while the pages are being requested. An anime repeated across pages is stored once, but one that moves to a page already read can be missed.

## Rate Limiting

The public limit is 4 requests per second and 120 per minute. The pipeline waits 1 second between pages, which keeps it below both.

Connection failures and temporary errors (HTTP 429, 500, 502, 503 and 504) are retried up to 3 times, with increasing waits. Other errors stop the pipeline.

## Historical Data

The API only returns current data. A day without a collection cannot be recovered later, so the pipeline refuses to extract for any date other than today.

## Entities

| Entity | JSON Path |
|---------|-----------|
| Anime | `data[]` |
| Genre | `data[].genres[]` |
| Studio | `data[].studios[]` |
| Theme | `data[].themes[]` |

## Fields Used

### Anime

- mal_id
- title
- type
- episodes
- status
- score
- scored_by
- season
- year
- rating

### Daily Snapshot

- score
- scored_by
- rank
- popularity
- members
- favorites

### Genre

- mal_id
- name

### Studio

- mal_id
- name

### Theme

- mal_id
- name

## Out of Scope

The following fields are kept in the raw JSON but not loaded into the database (main examples):

- images
- trailer
- synopsis
- background
- broadcast
- source
- producers
- licensors
- demographics
- explicit_genres

Reasons:

- They are not part of the proposed relational model.
- They are not needed for the planned analytical queries.
- They increase implementation complexity without contributing to the learning objectives.

## Observations

`mal_id` values are not sequential: many IDs do not exist and return HTTP 404. On Tenrai, for example, `/anime/1` exists and `/anime/10` does not.

For this reason, the pipeline retrieves data from the `/top/anime` endpoint using pagination instead of iterating over individual anime IDs.

## Design Decisions

- Use `/top/anime` as the ingestion source.
- Retrieve data using pagination.
- Preserve the original JSON responses in the Bronze layer.
- Use `mal_id` as the natural key.
- Model Anime, Genre, Studio, Theme, their relationships, and a daily snapshot of the metrics.
- Keep characters, reviews, recommendations, and other entities outside the MVP scope.
- Store the relational model in PostgreSQL (Silver layer).
- Perform analytical queries directly in SQL (Gold layer, planned).
