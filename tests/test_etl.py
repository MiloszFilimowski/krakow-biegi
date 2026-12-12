"""Sprawdza cały proces na prawdziwych plikach z data/raw."""

import sqlite3

import pytest

from biegi.etl import run_etl


@pytest.fixture(scope="module")
def database(tmp_path_factory):
    database_path = tmp_path_factory.mktemp("db") / "biegi.db"
    summary, remarks = run_etl(database_path=database_path)
    connection = sqlite3.connect(database_path)
    yield connection, summary, remarks
    connection.close()


def query(connection, sql):
    return connection.execute(sql).fetchall()


def test_every_source_row_becomes_an_edition(database):
    _, summary, _ = database
    assert summary["edycja"] == 203
    assert summary["bieg"] == 12


def test_only_remark_is_the_athlete_listed_under_two_countries(database):
    _, _, remarks = database
    assert len(remarks) == 1
    assert remarks[0].startswith("Lilia Fiskovicz")


def test_marathon_numbers_match_the_source(database):
    connection, _, _ = database
    rows = query(
        connection,
        "SELECT e.rok, e.uczestnicy, e.kobiety FROM edycja e JOIN bieg b ON b.id_biegu = e.id_biegu "
        "WHERE b.nazwa = 'Cracovia Maraton' AND e.rok IN (2002, 2026) ORDER BY e.rok",
    )
    assert rows == [(2002, 718, 29), (2026, 6670, 1283)]


def test_no_race_was_held_in_2020(database):
    connection, _, _ = database
    assert query(connection, "SELECT COUNT(*) FROM edycja WHERE rok = 2020 AND czy_odbyla_sie = 1") == [(0,)]


def test_spelling_variants_are_one_athlete(database):
    connection, _, _ = database
    rows = query(
        connection,
        "SELECT z.imie_nazwisko, COUNT(*) FROM zwyciestwo w JOIN zawodnik z ON z.id_zawodnika = w.id_zawodnika "
        "WHERE z.imie_nazwisko LIKE '%Kimaiyo' GROUP BY z.imie_nazwisko",
    )
    assert rows == [("Hilary Kiptum Maiyo Kimaiyo", 7)]


def test_view_gives_share_of_women_and_yearly_change(database):
    connection, _, _ = database
    rows = query(
        connection,
        "SELECT udzial_kobiet_proc, zmiana_rok_do_roku_proc FROM v_edycja_miary "
        "WHERE bieg = 'Cracovia Maraton' AND rok = 2026",
    )
    assert rows == [(19.2, 5.4)]
