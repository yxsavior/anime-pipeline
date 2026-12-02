import pytest

from src.loading.postgres import connect, insert_animes


def make_row(score):
    # mal_id negativo: não colide com dados reais
    return (-1, "Test", "TV", 12, "Finished Airing", None, score, 100, None, None)


@pytest.mark.integration
def test_existing_anime_is_updated():
    with connect() as conn:
        try:
            insert_animes(conn, [make_row(7.0)])
            insert_animes(conn, [make_row(9.0)])

            query = "SELECT score FROM anime WHERE mal_id = -1"
            score = conn.execute(query).fetchone()[0]

            assert score == 9
        finally:
            conn.rollback()
