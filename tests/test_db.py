import psycopg
import pytest

from src.config import settings


@pytest.mark.integration
def test_connection():
    with psycopg.connect(settings.DATABASE_URL) as conn:
        result = conn.execute("SELECT 1").fetchone()

    assert result == (1,)
