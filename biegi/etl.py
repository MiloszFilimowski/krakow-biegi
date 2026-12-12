"""Proces ETL. Uruchomienie: uv run python -m biegi.etl [--download]"""

import argparse

from biegi.extract import download_all
from biegi.load import build_database
from biegi.sources import DATABASE_PATH, RACES
from biegi.transform import read_raw_table, transform_table


def run_etl(should_download=False, database_path=DATABASE_PATH):
    if should_download:
        download_all()

    editions, wins = [], []
    for race in RACES:
        race_editions, race_wins = transform_table(race, read_raw_table(race))
        editions += race_editions
        wins += race_wins
    return build_database(editions, wins, database_path)


def main():
    parser = argparse.ArgumentParser(description="Buduje bazę biegi.db z danych portalu Otwarte Dane Kraków.")
    parser.add_argument("--download", action="store_true", help="najpierw pobierz świeże dane z portalu")
    arguments = parser.parse_args()

    summary, remarks = run_etl(should_download=arguments.download)
    print(f"Baza: {DATABASE_PATH}")
    for name, count in summary.items():
        print(f"  {name}: {count}")
    print(f"Uwagi: {len(remarks)}")
    for remark in remarks:
        print(f"  - {remark}")


if __name__ == "__main__":
    main()
