import pandas as pd
import pytest

from biegi.analysis import (
    attendance_by_year,
    growing_races,
    latest_vs_baseline,
    totals_by_year,
    women_share_by_race,
    women_share_in_year,
)


def editions(rows):
    columns = ["bieg", "rok", "czy_odbyla_sie", "uczestnicy", "mezczyzni", "kobiety"]
    return pd.DataFrame(rows, columns=columns)


RACES = editions(
    [
        ("Maraton", 2018, 1, 1000, 900, 100),
        ("Maraton", 2019, 1, 1000, 800, 200),
        ("Maraton", 2020, 0, None, None, None),
        ("Maraton", 2026, 1, 1500, 1200, 300),
        ("Piątka", 2019, 1, 400, 200, 200),
        ("Piątka", 2026, 1, 1000, 400, 600),
        ("Bieg Kobiet", 2026, 1, 500, 0, 500),
    ]
)


def test_totals_add_up_all_races_held_in_a_year():
    totals = totals_by_year(RACES).set_index("rok")

    assert totals.loc[2026, "uczestnicy"] == 3000
    assert totals.loc[2026, "liczba_biegow"] == 3
    assert 2020 not in totals.index


def test_share_of_women_leaves_out_women_only_races():
    yearly = attendance_by_year(RACES)

    assert women_share_in_year(yearly, 2026) == pytest.approx(36.0)


def test_share_of_women_is_none_for_a_year_without_mixed_races():
    assert women_share_in_year(attendance_by_year(RACES), 2020) is None


def test_share_by_race_compares_first_and_last_edition():
    shares = women_share_by_race(attendance_by_year(RACES)).set_index("bieg")

    assert list(shares.index) == ["Maraton", "Piątka"]
    assert shares.loc["Maraton", "udzial_na_poczatku"] == pytest.approx(10.0)
    assert shares.loc["Piątka", "udzial_na_koncu"] == pytest.approx(60.0)


def test_latest_edition_is_compared_with_2019():
    latest = latest_vs_baseline(RACES).set_index("bieg")["proc_poziomu_2019"]

    assert latest.to_dict() == {"Maraton": 150.0, "Piątka": 250.0}


def test_growth_skips_races_with_short_history():
    assert growing_races(RACES, min_editions=3)["bieg"].tolist() == ["Maraton"]


def test_share_by_year_adds_up_mixed_races_only():
    from biegi.analysis import women_share_by_year

    shares = women_share_by_year(attendance_by_year(RACES)).set_index("rok")["udzial_kobiet_proc"]

    assert shares.loc[2019] == pytest.approx(400 / 1400 * 100)
    assert shares.loc[2026] == pytest.approx(36.0)


def test_latest_change_compares_with_previous_year_with_data():
    from biegi.analysis import latest_change

    change = latest_change(pd.Series({2019: 100.0, 2020: None, 2026: 150.0}))

    assert change == {"rok": 2026, "wartosc": 150.0, "poprzedni_rok": 2019, "zmiana": 50.0}


def test_latest_change_without_history_has_no_change():
    from biegi.analysis import latest_change

    assert latest_change(pd.Series({2026: 10.0}))["zmiana"] is None
    assert latest_change(pd.Series(dtype=float)) is None
