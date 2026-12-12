"""Funkcje czyszczące pojedyncze wartości z danych źródłowych."""

import re

NO_TIMING_MARKER = "bez pomiaru czasu"
SECONDS_PER_MINUTE = 60
SECONDS_PER_HOUR = 3600

ROMAN_VALUES = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
ROMAN_PATTERN = re.compile(r"[IVXLC]+")
TIME_PATTERN = re.compile(r"(\d{1,2}):(\d{2}):(\d{2})$")
DISTANCE_PATTERN = re.compile(r"(\d+)\s*m$")

POLISH_MONTHS = {
    "stycznia": 1,
    "lutego": 2,
    "marca": 3,
    "kwietnia": 4,
    "maja": 5,
    "czerwca": 6,
    "lipca": 7,
    "sierpnia": 8,
    "września": 9,
    "października": 10,
    "listopada": 11,
    "grudnia": 12,
}

COUNTRY_CORRECTIONS = {"Wegry": "Węgry"}

# Ten sam zawodnik zapisany w źródle na kilka sposobów: wariant -> pisownia przyjęta w bazie.
ATHLETE_CORRECTIONS = {
    "Hillary Kiptum Maiyo Kimaiyo": "Hilary Kiptum Maiyo Kimaiyo",
    "Killary Kuptum Kimaijo": "Hilary Kiptum Maiyo Kimaiyo",
    "Bogdan Semenowych": "Bogdan Semenovych",
    "Lilia Fiskovici": "Lilia Fiskovicz",
    "Lilia Fiskowicz": "Lilia Fiskovicz",
    "Viktoria Kaluzhna": "Viktoria Kaliuzhna",
    "Swietłana Sanko": "Svitlana Sanko",
    "Salo Taras": "Taras Salo",
    "Valentine Jebet": "Valentine Jebet-Benedek",
    "Derrick Chege Njorge": "Derrick Njorege Chege",
    "Caroline Mjebet Korir": "Caroline Jebel Korir",
    "Anastazja Padalińska": "Anastasiya Padalinskaya",
    "Ewa Brych- Pająk": "Ewa Brych-Pająk",
}


def clean_text(value):
    if value is None:
        return None
    text = " ".join(str(value).split())
    return text or None


def to_int(value):
    text = clean_text(value)
    if text is None:
        return None
    return int(float(text))


def roman_to_int(value):
    text = clean_text(value)
    if text is None or not ROMAN_PATTERN.fullmatch(text):
        return None
    total = 0
    for symbol, next_symbol in zip(text, text[1:] + " "):
        symbol_value = ROMAN_VALUES[symbol]
        is_subtracted = ROMAN_VALUES.get(next_symbol, 0) > symbol_value
        total += -symbol_value if is_subtracted else symbol_value
    return total


def time_to_seconds(value):
    text = clean_text(value)
    if text is None:
        return None
    match = TIME_PATTERN.search(text)
    if match is None:
        return None
    hours, minutes, seconds = (int(part) for part in match.groups())
    return hours * SECONDS_PER_HOUR + minutes * SECONDS_PER_MINUTE + seconds


def parse_polish_date(value):
    text = clean_text(value)
    if text is None:
        return None
    day, month_name, year = text.split(" ")
    return f"{int(year):04d}-{POLISH_MONTHS[month_name]:02d}-{int(day):02d}"


def parse_distance_m(value):
    text = clean_text(value)
    if text is None:
        return None
    match = DISTANCE_PATTERN.search(text)
    if match is None:
        raise ValueError(f"Nie rozumiem dystansu: {value!r}")
    return int(match.group(1))


def canonical_country(value):
    text = clean_text(value)
    if text is None or text == NO_TIMING_MARKER:
        return None
    return COUNTRY_CORRECTIONS.get(text, text)


def canonical_athlete(value):
    text = clean_text(value)
    if text is None or text == NO_TIMING_MARKER:
        return None
    return ATHLETE_CORRECTIONS.get(text, text)
