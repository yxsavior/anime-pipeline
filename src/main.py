import argparse
import logging
import time
from contextlib import contextmanager
from datetime import date

from src.config import settings
from src.ingestion.extract import extract_api_data
from src.loading.postgres import load_data
from src.transformation.transform import transform_data
from src.transformation.validation import check_data
from src.utils.storage import save_processed_data


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Anime pipeline")
    parser.add_argument("--date", type=date.fromisoformat, default=date.today())
    parser.add_argument("--skip-extract", action="store_true")
    args = parser.parse_args(argv)

    # a API só devolve dados atuais
    if args.date != date.today() and not args.skip_extract:
        parser.error("a past or future --date requires --skip-extract")

    return args


@contextmanager
def timed_step(name):
    logging.info("%s...", name)
    start = time.perf_counter()
    yield
    logging.info("%s finished in %.1fs", name, time.perf_counter() - start)


def main():
    args = parse_args()
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
    )

    settings.validate()

    run_date = args.date.isoformat()
    logging.info("Pipeline started for date %s", run_date)

    if not args.skip_extract:
        with timed_step("Extract"):
            extract_api_data(run_date)

    with timed_step("Transform"):
        data = transform_data(run_date)
        for table, records in data.items():
            logging.info("%s: %d records", table, len(records))

    with timed_step("Validate"):
        check_data(data)

    with timed_step("Save processed"):
        save_processed_data(data, run_date)

    with timed_step("Load"):
        load_data(run_date)

    logging.info("Pipeline completed successfully.")


if __name__ == "__main__":
    main()
