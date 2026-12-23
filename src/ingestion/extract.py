import logging
import time
from pathlib import Path

from src.config import settings
from src.ingestion.api_client import get_top_anime
from src.utils.storage import save_json_file


def extract_api_data(run_date):

    output_dir = Path(settings.RAW_DATA_DIR) / run_date

    pages = []
    page = 1

    logging.info("Starting top anime extraction")

    while True:
        logging.info("Fetching page %s", page)

        data = get_top_anime(page)

        pages.append(data)

        logging.info("Fetched page %s with %d records", page, len(data["data"]))

        if not data["pagination"]["has_next_page"]:
            break

        if page >= settings.MAX_PAGES:
            logging.info(
                "Reached maximum page limit of %s. Stopping extraction.",
                settings.MAX_PAGES,
            )
            break

        # evita exceder o limite de requisições da API
        time.sleep(settings.REQUEST_DELAY)

        page += 1

    # só grava no fim: uma falha na API não mistura duas coletas do mesmo dia
    for old_file in output_dir.glob("top_anime_page_*.json"):
        old_file.unlink()

    for number, data in enumerate(pages, start=1):
        save_json_file(
            data=data, directory=output_dir, filename=f"top_anime_page_{number}.json"
        )

    logging.info("Extraction completed: %d pages saved", len(pages))
