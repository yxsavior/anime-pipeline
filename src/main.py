import argparse
import logging
from datetime import date

from src.config import settings
from src.ingestion.extract import extract_api_data
from src.loading.postgres import load_data
from src.transformation.transform import transform_data
from src.transformation.validation import print_validation_report, save_validated_data


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Anime pipeline")
    parser.add_argument("--date", type=date.fromisoformat, default=date.today())
    parser.add_argument("--skip-extract", action="store_true")
    args = parser.parse_args(argv)

    # a API só devolve dados atuais
    if args.date != date.today() and not args.skip_extract:
        parser.error("a past or future --date requires --skip-extract")

    return args


def main():
    args = parse_args()
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
    )

    settings.validate()

    run_date = args.date.isoformat()  # formato: '2026-07-20'

    # ingestão (salva em data/raw com a data de hoje)
    if not args.skip_extract:
        logging.info("Step 1/5: Extracting data from API...")
        extract_api_data(run_date)

    # transformação (lê dados de uma pasta específica em data/raw)
    logging.info(f"Step 2/5: Transforming raw data for date: {run_date}")
    transformed_data = transform_data(run_date)

    # valida e mostra o resumo no console
    logging.info("Step 3/5: Showing validation summary...")
    print_validation_report(transformed_data)

    # salva em data/processed
    logging.info(f"Step 4/5: Saving validated data for date: {run_date}")
    save_validated_data(transformed_data, run_date)

    # carrega os dados no PostgreSQL
    logging.info(f"Step 5/5: Loading data into PostgreSQL for date: {run_date}")
    load_data(run_date)

    logging.info("Pipeline completed successfully.")


if __name__ == "__main__":
    main()
