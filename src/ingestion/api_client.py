import requests
from requests.adapters import HTTPAdapter
from urllib3.util import Retry

from src.config import settings

retry = Retry(
    total=3,
    backoff_factor=2,
    status_forcelist=[429, 500, 502, 503, 504],
)
session = requests.Session()
session.mount("https://", HTTPAdapter(max_retries=retry))


def get_top_anime(page):
    response = session.get(
        f"{settings.BASE_URL}/top/anime",
        params={"page": page},
        timeout=settings.REQUEST_TIMEOUT,
    )
    response.raise_for_status()
    return response.json()
