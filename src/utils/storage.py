import json
from pathlib import Path

from src.config import settings


def save_json_file(data, directory, filename):
    output_dir = Path(directory)
    output_dir.mkdir(parents=True, exist_ok=True)

    file_path = output_dir / filename

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(
            data,
            f,
            ensure_ascii=False,
            indent=4,
        )


def save_processed_data(data, run_date):
    output_dir = Path(settings.PROCESSED_DATA_DIR) / run_date

    for table_name, records in data.items():
        save_json_file(records, output_dir, f"{table_name}.json")
