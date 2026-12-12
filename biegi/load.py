"""Load: buduje bazę SQLite od zera i sprawdza, czy dane są spójne."""

import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

from biegi.sources import CATEGORIES, CONTINENT_BY_COUNTRY, RACES

SCHEMA_PATH = Path(__file__).with_name("schema.sql")


def choose_athlete_countries(wins):
    """Jeden kraj na zawodnika: ten, który w źródle pojawia się przy nim najczęściej."""
    countries_by_athlete = defaultdict(Counter)
    for win in wins:
        countries_by_athlete[win.athlete].update([win.country] if win.country else [])

    chosen, conflicts = {}, []
    for athlete, countries in countries_by_athlete.items():
        chosen[athlete] = countries.most_common(1)[0][0] if countries else None
        if len(countries) > 1:
            conflicts.append(f"{athlete}: {dict(countries)} -> przyjęto {chosen[athlete]}")
    return chosen, conflicts


def insert_dictionaries(connection, athlete_countries):
    connection.executemany("INSERT INTO kategoria (nazwa) VALUES (?)", [(name,) for name in CATEGORIES])
    connection.executemany(
        "INSERT INTO bieg (id_kategorii, nazwa, impreza, tabela_zrodlowa) "
        "VALUES ((SELECT id_kategorii FROM kategoria WHERE nazwa = ?), ?, ?, ?)",
        [(race.category, race.name, race.event, race.source_table) for race in RACES],
    )

    countries = sorted({country for country in athlete_countries.values() if country})
    unknown = [country for country in countries if country not in CONTINENT_BY_COUNTRY]
    if unknown:
        raise ValueError(f"Brak kontynentu w słowniku krajów (biegi/sources.py) dla: {unknown}")
    connection.executemany(
        "INSERT INTO kraj (nazwa, kontynent) VALUES (?, ?)",
        [(country, CONTINENT_BY_COUNTRY[country]) for country in countries],
    )
    connection.executemany(
        "INSERT INTO zawodnik (id_kraju, imie_nazwisko) "
        "VALUES ((SELECT id_kraju FROM kraj WHERE nazwa = ?), ?)",
        [(country, athlete) for athlete, country in sorted(athlete_countries.items())],
    )


def insert_editions(connection, editions):
    connection.executemany(
        "INSERT INTO edycja (id_biegu, rok, numer_edycji, nazwa_wydarzenia, data_wydarzenia, dystans_m, "
        "czy_odbyla_sie, uczestnicy, mezczyzni, kobiety) "
        "VALUES ((SELECT id_biegu FROM bieg WHERE nazwa = ?), ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [
            (
                edition.race_name,
                edition.year,
                edition.edition_number,
                edition.event_name,
                edition.event_date,
                edition.distance_m,
                int(edition.was_held),
                edition.participants,
                edition.men,
                edition.women,
            )
            for edition in editions
        ],
    )


def insert_wins(connection, wins):
    connection.executemany(
        "INSERT INTO zwyciestwo (id_edycji, id_zawodnika, klasyfikacja, czas_s) VALUES ("
        "(SELECT e.id_edycji FROM edycja e JOIN bieg b ON b.id_biegu = e.id_biegu "
        " WHERE b.nazwa = ? AND e.rok = ? AND e.dystans_m = ?), "
        "(SELECT id_zawodnika FROM zawodnik WHERE imie_nazwisko = ?), ?, ?)",
        [
            (win.race_name, win.year, win.distance_m, win.athlete, win.classification, win.time_s)
            for win in wins
        ],
    )


def check_database(connection, source_row_count):
    problems = []
    edition_count = connection.execute("SELECT COUNT(*) FROM edycja").fetchone()[0]
    if edition_count != source_row_count:
        problems.append(f"Liczba edycji ({edition_count}) różni się od liczby wierszy w źródle ({source_row_count})")

    wrong_sums = connection.execute(
        "SELECT b.nazwa, e.rok, e.uczestnicy, e.mezczyzni, e.kobiety FROM edycja e "
        "JOIN bieg b ON b.id_biegu = e.id_biegu "
        "WHERE e.uczestnicy IS NOT NULL AND e.mezczyzni IS NOT NULL AND e.kobiety IS NOT NULL "
        "AND e.mezczyzni + e.kobiety <> e.uczestnicy"
    ).fetchall()
    problems += [
        f"{race} {year}: mężczyźni ({men}) + kobiety ({women}) <> uczestnicy ({total})"
        for race, year, total, men, women in wrong_sums
    ]

    broken_keys = connection.execute("PRAGMA foreign_key_check").fetchall()
    problems += [f"Niepoprawny klucz obcy: {tuple(row)}" for row in broken_keys]
    return problems


def build_database(editions, wins, database_path):
    """Tworzy bazę od nowa. Zwraca (podsumowanie, uwagi), gdzie uwagi to rozbieżności w danych."""
    database_path.unlink(missing_ok=True)
    athlete_countries, country_conflicts = choose_athlete_countries(wins)

    connection = sqlite3.connect(database_path)
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        with connection:
            insert_dictionaries(connection, athlete_countries)
            insert_editions(connection, editions)
            insert_wins(connection, wins)
        problems = check_database(connection, source_row_count=len(editions))
        summary = {
            table: connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            for table in ("kategoria", "bieg", "edycja", "zwyciestwo", "zawodnik", "kraj")
        }
        summary["edycje, które się odbyły"] = sum(edition.was_held for edition in editions)
    finally:
        connection.close()
    return summary, country_conflicts + problems
