"""Extract: pobiera tabele z API portalu Otwarte Dane Kraków i zapisuje je bez zmian."""

import time

import requests

from biegi.sources import RACES, RAW_DIR

REQUEST_TIMEOUT_S = 30
MAX_ATTEMPTS = 5
RETRY_DELAY_S = 4
# API portalu odpowiada tylko na zapytania wyglądające jak z przeglądarki.
REQUEST_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/131 Safari/537.36",
    "Accept": "application/json",
    "Origin": "https://otwartedane.um.krakow.pl",
    "Referer": "https://otwartedane.um.krakow.pl/",
}


def download_table(race):
    last_error = None
    for _ in range(MAX_ATTEMPTS):
        try:
            response = requests.get(race.url, headers=REQUEST_HEADERS, timeout=REQUEST_TIMEOUT_S)
            response.raise_for_status()
            if "value" not in response.json():
                raise ValueError("odpowiedź bez pola 'value'")
            return response.content
        except (requests.RequestException, ValueError) as error:
            last_error = error
            time.sleep(RETRY_DELAY_S)
    raise RuntimeError(f"Nie udało się pobrać tabeli {race.source_table}: {last_error}")


def download_all():
    """Pobiera wszystkie tabele. Plik jest nadpisywany dopiero po udanym pobraniu."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for race in RACES:
        race.raw_path.write_bytes(download_table(race))
        print(f"pobrano: {race.source_table}")
