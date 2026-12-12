import pytest

from biegi.cleaning import (
    canonical_athlete,
    canonical_country,
    clean_text,
    parse_distance_m,
    parse_polish_date,
    roman_to_int,
    time_to_seconds,
    to_int,
)


@pytest.mark.parametrize(
    ("roman", "expected"),
    [("I", 1), ("IV", 4), ("XIV", 14), ("XXIII", 23), ("XI ", 11)],
)
def test_roman_to_int_reads_edition_numbers(roman, expected):
    assert roman_to_int(roman) == expected


@pytest.mark.parametrize("value", [None, "", "brak wydarzenia", "ABC"])
def test_roman_to_int_returns_none_for_text_that_is_not_a_number(value):
    assert roman_to_int(value) is None


def test_time_to_seconds_reads_hours_minutes_seconds():
    assert time_to_seconds("02:19:23") == 8363


def test_time_to_seconds_reads_time_stored_as_date_and_time():
    assert time_to_seconds("1900-01-01T00:12:29") == 749


@pytest.mark.parametrize("value", [None, "", "bez pomiaru czasu"])
def test_time_to_seconds_returns_none_when_there_is_no_time(value):
    assert time_to_seconds(value) is None


def test_clean_text_removes_extra_spaces():
    assert clean_text("  Paweł Ciężki  ") == "Paweł Ciężki"
    assert clean_text("Philice Cheboriot  Kipkerio") == "Philice Cheboriot Kipkerio"


@pytest.mark.parametrize("value", [None, "", "   "])
def test_clean_text_returns_none_for_empty_values(value):
    assert clean_text(value) is None


@pytest.mark.parametrize(
    ("value", "expected"),
    [(2.002e3, 2002), ("1", 1), (718, 718), (None, None), ("", None)],
)
def test_to_int_reads_numbers_stored_as_fractions_or_text(value, expected):
    assert to_int(value) == expected


def test_parse_polish_date_returns_iso_date():
    assert parse_polish_date("10 marca 2024") == "2024-03-10"
    assert parse_polish_date("8 marca 2026") == "2026-03-08"


def test_parse_polish_date_returns_none_without_date():
    assert parse_polish_date(None) is None


@pytest.mark.parametrize(("value", "expected"), [("2000 m", 2000), ("10000m", 10000)])
def test_parse_distance_m_reads_metres(value, expected):
    assert parse_distance_m(value) == expected


def test_canonical_country_fixes_typos_and_spaces():
    assert canonical_country("Wegry") == "Węgry"
    assert canonical_country("Mołdawia ") == "Mołdawia"
    assert canonical_country("Polska") == "Polska"


def test_canonical_country_returns_none_for_no_timing_marker():
    assert canonical_country("bez pomiaru czasu") is None


def test_canonical_athlete_joins_spelling_variants():
    assert canonical_athlete("Hillary Kiptum Maiyo Kimaiyo") == "Hilary Kiptum Maiyo Kimaiyo"
    assert canonical_athlete("Salo Taras ") == "Taras Salo"
    assert canonical_athlete("Rafał Wilk") == "Rafał Wilk"


def test_canonical_athlete_returns_none_for_no_timing_marker():
    assert canonical_athlete("bez pomiaru czasu") is None
