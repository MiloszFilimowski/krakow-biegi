from biegi.sources import CATEGORY_RUN, Race
from biegi.transform import transform_table

MARATHON = Race("Cracovia Maraton", CATEGORY_RUN, "Cracovia Maraton", "x/v1/Cracovia_Maraton", 42195)
FIVE = Race("Krakowska Piątka", CATEGORY_RUN, "Krakowska Piątka", "x/v1/Krakowska_Piatka", 5000)
WOMEN = Race("Krakowski Bieg Kobiet", CATEGORY_RUN, "Krakowski Bieg Kobiet", "x/v1/Bieg_Kobiet", is_women_only=True)

FULL_ROW = {
    "Lp": 1.0,
    "Rok": 2.002e3,
    "Edycja": "I",
    "Uczestnicy_ogółem": 718.0,
    "Mężczyźni": 689.0,
    "Kobiety": 29.0,
    "Zwycięzca_mężczyzna": "Thomas Magut",
    "Narodowość zwycięzcy_mężczyzna": "Kenia",
    "Czas zwycięzcy_mężczyzna": "02:19:23",
    "Zwycięzca_kobieta": "Mirela Zięcina ",
    "Narodowość zwycięzcy_kobieta": "Polska",
    "Czas zwycięzcy_kobieta": "03:02:15",
}
EMPTY_FIELDS = {key: None for key in FULL_ROW if key not in ("Lp", "Rok", "Edycja")}


def test_full_row_becomes_one_edition_and_two_wins():
    editions, wins = transform_table(MARATHON, [FULL_ROW])

    edition = editions[0]
    assert (edition.race_name, edition.year, edition.edition_number) == ("Cracovia Maraton", 2002, 1)
    assert (edition.participants, edition.men, edition.women) == (718, 689, 29)
    assert edition.distance_m == 42195
    assert edition.was_held is True
    assert [(win.classification, win.athlete, win.country, win.time_s) for win in wins] == [
        ("M", "Thomas Magut", "Kenia", 8363),
        ("K", "Mirela Zięcina", "Polska", 10935),
    ]


def test_year_marked_as_no_event_is_kept_as_not_held():
    row = {**FULL_ROW, **EMPTY_FIELDS, "Rok": 2020.0, "Edycja": "brak wydarzenia"}

    editions, wins = transform_table(MARATHON, [row])

    assert editions[0].was_held is False
    assert editions[0].edition_number is None
    assert editions[0].participants is None
    assert wins == []


def test_row_without_any_data_is_not_held_even_with_edition_number():
    row = {**FULL_ROW, **EMPTY_FIELDS, "Rok": 2020.0, "Edycja": "VII"}

    editions, _ = transform_table(MARATHON, [row])

    assert editions[0].was_held is False
    assert editions[0].edition_number == 7


def test_participants_column_has_several_names_in_the_source():
    row = {key: value for key, value in FULL_ROW.items() if key != "Uczestnicy_ogółem"}

    editions, _ = transform_table(MARATHON, [{**row, "Uczestnicy": 718}])

    assert editions[0].participants == 718


def test_event_name_replaces_edition_number_in_some_tables():
    row = {key: value for key, value in FULL_ROW.items() if key != "Edycja"}

    held, _ = transform_table(FIVE, [{**row, "Nazwa Wydarzenia": "Piątka dla Niepodległej"}])
    missing, _ = transform_table(FIVE, [{**row, **EMPTY_FIELDS, "Nazwa Wydarzenia": "brak wydarzeń"}])

    assert held[0].event_name == "Piątka dla Niepodległej"
    assert held[0].edition_number is None
    assert missing[0].event_name is None
    assert missing[0].was_held is False


def test_no_timing_marker_gives_edition_without_winners():
    row = {
        **FULL_ROW,
        "Zwycięzca_mężczyzna": "bez pomiaru czasu",
        "Narodowość zwycięzcy_mężczyzna": "bez pomiaru czasu",
        "Czas zwycięzcy_mężczyzna": None,
        "Zwycięzca_kobieta": "bez pomiaru czasu",
        "Narodowość zwycięzcy_kobieta": "bez pomiaru czasu",
        "Czas zwycięzcy_kobieta": None,
    }

    editions, wins = transform_table(MARATHON, [row])

    assert editions[0].was_held is True
    assert wins == []


def test_winner_without_time_is_kept():
    _, wins = transform_table(MARATHON, [{**FULL_ROW, "Czas zwycięzcy_mężczyzna": None}])

    assert wins[0].athlete == "Thomas Magut"
    assert wins[0].time_s is None


def test_women_only_race_reads_its_own_columns():
    row = {
        "Lp": 4,
        "Rok": 2026,
        "Data": "8 marca 2026",
        "Nazwa Wydarzenia": "Medicover Sport 3. Krakowski Bieg Kobiet",
        "Dystans": "10000m",
        "Uczestniczki": 898,
        "Zwyciężczyni": "Paulina Gaj",
        "Czas zwyciężczyni": "00:35:59",
    }

    editions, wins = transform_table(WOMEN, [row])

    edition = editions[0]
    assert (edition.distance_m, edition.event_date) == (10000, "2026-03-08")
    assert (edition.participants, edition.women, edition.men) == (898, 898, 0)
    assert [(win.classification, win.athlete, win.country, win.time_s) for win in wins] == [
        ("K", "Paulina Gaj", None, 2159)
    ]


def test_numbers_stored_as_text_are_read():
    row = {**FULL_ROW, "Uczestnicy_ogółem": "1", "Mężczyźni": "1", "Kobiety": "0"}

    editions, _ = transform_table(MARATHON, [row])

    assert (editions[0].participants, editions[0].men, editions[0].women) == (1, 1, 0)
