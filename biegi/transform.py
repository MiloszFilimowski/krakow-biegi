"""Transform: zamienia surowe tabele z portalu na jednolite edycje i zwycięstwa."""

import json
from dataclasses import dataclass

import pandas as pd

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

NOT_HELD_PREFIX = "brak"
CLASSIFICATION_MEN = "M"
CLASSIFICATION_WOMEN = "K"

# Nazwa kolumny w źródle -> jedna nazwa używana w projekcie.
COLUMN_ALIASES = {
    "Rok": "year",
    "Edycja": "edition",
    "Nazwa Wydarzenia": "event_name",
    "Data": "event_date",
    "Dystans": "distance",
    "Uczestnicy_ogółem": "participants",
    "Uczestnicy": "participants",
    "Uczestniczki": "participants",
    "Mężczyźni": "men",
    "Kobiety": "women",
    "Zwycięzca_mężczyzna": "winner_M",
    "Narodowość zwycięzcy_mężczyzna": "country_M",
    "Czas zwycięzcy_mężczyzna": "time_M",
    "Zwycięzca_kobieta": "winner_K",
    "Narodowość zwycięzcy_kobieta": "country_K",
    "Czas zwycięzcy_kobieta": "time_K",
    "Zwyciężczyni": "winner_K",
    "Czas zwyciężczyni": "time_K",
}


@dataclass(frozen=True)
class Edition:
    race_name: str
    year: int
    edition_number: int | None
    event_name: str | None
    event_date: str | None
    distance_m: int
    was_held: bool
    participants: int | None
    men: int | None
    women: int | None


@dataclass(frozen=True)
class Win:
    race_name: str
    year: int
    distance_m: int
    classification: str
    athlete: str
    country: str | None
    time_s: int | None


def read_raw_table(race):
    with race.raw_path.open(encoding="utf-8") as raw_file:
        return json.load(raw_file)["value"]


def unify_columns(rows):
    table = pd.DataFrame(rows).rename(columns=COLUMN_ALIASES)
    table = table[[column for column in table.columns if column in set(COLUMN_ALIASES.values())]]
    return table.astype(object).where(table.notna(), None).to_dict("records")


def is_marked_not_held(text):
    return text is not None and text.lower().startswith(NOT_HELD_PREFIX)


def read_winner(race, row, year, distance_m, classification):
    athlete = canonical_athlete(row.get(f"winner_{classification}"))
    if athlete is None:
        return None
    return Win(
        race_name=race.name,
        year=year,
        distance_m=distance_m,
        classification=classification,
        athlete=athlete,
        country=canonical_country(row.get(f"country_{classification}")),
        time_s=time_to_seconds(row.get(f"time_{classification}")),
    )


def transform_row(race, row):
    year = to_int(row["year"])
    edition_text = clean_text(row.get("edition"))
    event_name = clean_text(row.get("event_name"))
    distance_m = parse_distance_m(row.get("distance")) or race.distance_m
    participants = to_int(row.get("participants"))
    men = 0 if race.is_women_only and participants is not None else to_int(row.get("men"))
    women = participants if race.is_women_only else to_int(row.get("women"))

    classifications = (CLASSIFICATION_MEN, CLASSIFICATION_WOMEN)
    wins = [read_winner(race, row, year, distance_m, classification) for classification in classifications]
    wins = [win for win in wins if win is not None]

    is_marked = is_marked_not_held(edition_text) or is_marked_not_held(event_name)
    has_data = participants is not None or bool(wins)
    edition = Edition(
        race_name=race.name,
        year=year,
        edition_number=roman_to_int(edition_text),
        event_name=None if is_marked_not_held(event_name) else event_name,
        event_date=parse_polish_date(row.get("event_date")),
        distance_m=distance_m,
        was_held=has_data and not is_marked,
        participants=participants,
        men=men,
        women=women,
    )
    return edition, wins


def transform_table(race, rows):
    editions, wins = [], []
    for row in unify_columns(rows):
        edition, edition_wins = transform_row(race, row)
        editions.append(edition)
        wins.extend(edition_wins)
    return editions, wins
