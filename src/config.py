import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


class Settings:
    # PostgreSQL
    POSTGRES_HOST = os.getenv("POSTGRES_HOST")
    POSTGRES_PORT = os.getenv("POSTGRES_PORT")
    POSTGRES_DB = os.getenv("POSTGRES_DB")
    POSTGRES_USER = os.getenv("POSTGRES_USER")
    POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")

    # API
    BASE_URL = "https://api.tenrai.org/v1"
    REQUEST_TIMEOUT = 30
    # limite público da API: 4 requisições/s e 120/min
    REQUEST_DELAY = 1
    MAX_PAGES = 40

    # Validation
    # a coleta normal tem 1000; a folga cobre animes repetidos entre páginas
    MIN_ANIMES = 900

    # Directories
    PROJECT_ROOT = Path(__file__).resolve().parent.parent
    RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
    PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"

    @property
    def database_url(self):
        return (
            f"postgresql://{self.POSTGRES_USER}:"
            f"{self.POSTGRES_PASSWORD}@"
            f"{self.POSTGRES_HOST}:"
            f"{self.POSTGRES_PORT}/"
            f"{self.POSTGRES_DB}"
        )

    def validate(self):
        required = (
            "POSTGRES_HOST",
            "POSTGRES_PORT",
            "POSTGRES_DB",
            "POSTGRES_USER",
            "POSTGRES_PASSWORD",
        )
        missing = [name for name in required if not getattr(self, name)]

        if missing:
            raise RuntimeError(
                f"Missing environment variables: {', '.join(missing)}. "
                "Check your .env file."
            )


settings = Settings()
