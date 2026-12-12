# Analiza frekwencji krakowskich imprez biegowych

Aplikacja: https://biegi.178.104.224.109.sslip.io

Aplikacja analityczna na danych z portalu [Otwarte Dane Kraków](https://otwartedane.um.krakow.pl) (lata 2002–2026).

## Uruchomienie

Wymagany jest [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run python -m biegi.etl            # buduje bazę data/biegi.db z plików w data/raw
uv run python -m biegi.etl --download # najpierw pobiera świeże dane z portalu
uv run pytest                         # testy
uv run streamlit run app.py           # aplikacja w przeglądarce
```

## Uruchomienie na serwerze (Docker)

```bash
docker compose up -d --build   # aplikacja na 127.0.0.1:3105, publicznie przez Caddy
```

## Układ projektu

- `biegi/sources.py` – słownik biegów (adres tabeli, kategoria, dystans) i krajów
- `biegi/extract.py` – pobieranie tabel z API portalu do `data/raw`
- `biegi/cleaning.py` – czyszczenie pojedynczych wartości (czas, numer edycji, nazwiska, kraje)
- `biegi/transform.py` – zamiana surowych tabel na edycje i zwycięstwa
- `biegi/load.py`, `biegi/schema.sql` – budowa bazy SQLite i kontrola danych
- `biegi/analysis.py` – miary liczone z bazy (frekwencja, udział kobiet, trend czasów)
- `biegi/charts.py`, `app.py` – wykresy i aplikacja Streamlit
- `docs/` – dokumentacja (`dokumentacja.md`, diagramy, `build.sh` buduje PDF i DOCX do `out/`)
