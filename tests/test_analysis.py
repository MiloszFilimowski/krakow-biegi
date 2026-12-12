import pandas as pd
import pytest

from biegi.analysis import (
    attendance_by_year,
    covid_recovery,
    format_time,
    race_growth,
    race_shares,
    repeat_winners,
    time_trend_s_per_year,
    wins_by_country,
)


def editions(rows):
    columns = ["bieg", "rok", "czy_odbyla_sie", "uczestnicy", "mezczyzni", "kobiety"]
    return pd.DataFrame(rows, columns=columns)


def wins(rows):
    columns = ["bieg", "rok", "klasyfikacja", "zawodnik", "kraj", "kontynent", "czas_s"]
    return pd.DataFrame(rows, columns=columns)


MARATHON = editions(
    [
        ("Maraton", 2018, 1, 1000, 800, 200),
        ("Maraton", 2019, 1, 1200, 900, 300),
        ("Maraton", 2020, 0, None, None, None),
        ("Maraton", 2021, 0, None, None, None),
        ("Maraton", 2022, 1, 600, 480, 120),
        ("Piątka", 2019, 1, 400, 200, 200),
        ("Piątka", 2022, 1, 600, 240, 360),
    ]
)


def test_attendance_skips_years_without_the_race_and_compares_with_previous_edition():
    result = attendance_by_year(MARATHON)
    marathon = result[result["bieg"] == "Maraton"]

    assert marathon["rok"].tolist() == [2018, 2019, 2022]
    assert marathon["zmiana_proc"].round(1).tolist()[1:] == [20.0, -50.0]
    assert pd.isna(marathon["zmiana_proc"].iloc[0])
    assert marathon["udzial_kobiet_proc"].round(1).tolist() == [20.0, 25.0, 20.0]


def test_attendance_adds_up_two_distances_run_in_one_year():
    two_distances = editions([("Bieg Kobiet", 2026, 1, 1844, 0, 1844), ("Bieg Kobiet", 2026, 1, 898, 0, 898)])

    result = attendance_by_year(two_distances)

    assert result["uczestnicy"].tolist() == [2742]


def test_covid_recovery_shows_attendance_as_percent_of_2019():
    result = covid_recovery(MARATHON)

    marathon = result[result["bieg"] == "Maraton"]
    assert marathon["rok"].tolist() == [2019, 2022]
    assert marathon["proc_poziomu_2019"].tolist() == [100.0, 50.0]


def test_covid_recovery_leaves_out_races_not_held_in_2019():
    only_new = editions([("Nowy", 2024, 1, 100, 50, 50)])

    assert covid_recovery(only_new).empty


def test_race_shares_add_up_to_100_percent_each_year():
    result = race_shares(MARATHON)

    year_2019 = result[result["rok"] == 2019].set_index("bieg")["udzial_proc"]
    assert year_2019.to_dict() == {"Maraton": 75.0, "Piątka": 25.0}


def test_race_growth_gives_average_yearly_growth_between_first_and_last_edition():
    result = race_growth(MARATHON).set_index("bieg")

    assert result.loc["Piątka", "pierwszy_rok"] == 2019
    assert result.loc["Piątka", "ostatni_rok"] == 2022
    assert result.loc["Piątka", "sredni_wzrost_roczny_proc"] == pytest.approx(14.47, abs=0.01)


WINS = wins(
    [
        ("Maraton", 2018, "M", "Jan A", "Kenia", "Afryka", 8000),
        ("Maraton", 2019, "M", "Jan A", "Kenia", "Afryka", 7900),
        ("Maraton", 2022, "M", "Piotr B", "Polska", "Europa", 7800),
        ("Maraton", 2018, "K", "Anna C", "Polska", "Europa", 9000),
        ("Bieg Kobiet", 2024, "K", "Ewa D", None, None, 400),
    ]
)


def test_wins_by_country_counts_wins_and_names_unknown_country():
    result = wins_by_country(WINS).set_index("kraj")["zwyciestwa"]

    assert result.to_dict() == {"Kenia": 2, "Polska": 2, "brak danych": 1}


def test_repeat_winners_lists_only_athletes_with_more_than_one_win():
    result = repeat_winners(WINS)

    assert result["zawodnik"].tolist() == ["Jan A"]
    assert result["zwyciestwa"].tolist() == [2]
    assert result["lata"].tolist() == ["2018, 2019"]


def test_time_trend_is_seconds_per_year():
    men = WINS[WINS["klasyfikacja"] == "M"]

    assert time_trend_s_per_year(men) == pytest.approx(-46.2, abs=0.1)


def test_time_trend_needs_at_least_two_editions():
    assert time_trend_s_per_year(WINS[WINS["klasyfikacja"] == "K"].head(1)) is None


@pytest.mark.parametrize(("seconds", "text"), [(8363, "2:19:23"), (749, "12:29"), (59, "0:59")])
def test_format_time_shows_hours_only_when_needed(seconds, text):
    assert format_time(seconds) == text
