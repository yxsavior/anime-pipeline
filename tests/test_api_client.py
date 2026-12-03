import pytest
import requests

from src.config import settings
from src.ingestion import api_client


def test_retries_only_temporary_errors():
    retry = api_client.session.get_adapter(settings.BASE_URL).max_retries

    assert retry.total == 3
    assert retry.is_retry("GET", 503)
    assert retry.is_retry("GET", 429)
    assert not retry.is_retry("GET", 404)


def test_http_error_raises(monkeypatch):
    def not_found(url, **kwargs):
        response = requests.Response()
        response.status_code = 404
        return response

    monkeypatch.setattr(api_client.session, "get", not_found)

    with pytest.raises(requests.HTTPError):
        api_client.get_top_anime(1)
