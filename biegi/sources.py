"""Słownik biegów: skąd pobrać każdą tabelę i czego źródło samo nie podaje (kategoria, dystans)."""

from dataclasses import dataclass
from pathlib import Path

API_BASE_URL = "https://api.um.krakow.pl"
PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_DIR / "data" / "raw"
DATABASE_PATH = PROJECT_DIR / "data" / "biegi.db"

CATEGORY_RUN = "bieg"
CATEGORY_SKATES = "rolki"
CATEGORY_WHEELCHAIR = "wózki i handbike"
CATEGORY_NORDIC_WALKING = "nordic walking"
CATEGORIES = (CATEGORY_RUN, CATEGORY_SKATES, CATEGORY_WHEELCHAIR, CATEGORY_NORDIC_WALKING)

MARATHON_M = 42195
MINI_MARATHON_M = 4200
MARATHON_API = "opendata-sport-cracovia-maraton/v1"
MARATHON_EVENT = "Cracovia Maraton"


@dataclass(frozen=True)
class Race:
    name: str
    category: str
    event: str
    api_path: str
    distance_m: int | None = None
    is_women_only: bool = False

    @property
    def source_table(self):
        return self.api_path.rsplit("/", 1)[-1]

    @property
    def raw_path(self):
        return RAW_DIR / f"{self.source_table.lower().replace('-', '_')}.json"

    @property
    def url(self):
        return f"{API_BASE_URL}/{self.api_path}"


RACES = (
    Race("Cracovia Maraton", CATEGORY_RUN, MARATHON_EVENT, f"{MARATHON_API}/Cracovia_Maraton", MARATHON_M),
    Race(
        "Mini Cracovia Maraton",
        CATEGORY_RUN,
        MARATHON_EVENT,
        f"{MARATHON_API}/Mini_Cracovia_Maraton",
        MINI_MARATHON_M,
    ),
    Race(
        "Cracovia Maraton na Rolkach",
        CATEGORY_SKATES,
        MARATHON_EVENT,
        f"{MARATHON_API}/Cracovia_Maraton_na_Rolkach",
        MARATHON_M,
    ),
    Race(
        "Cracovia Walkathon",
        CATEGORY_NORDIC_WALKING,
        MARATHON_EVENT,
        f"{MARATHON_API}/Cracovia_Walkathon",
        MINI_MARATHON_M,
    ),
    Race(
        "Cracovia Maraton HandBike",
        CATEGORY_WHEELCHAIR,
        MARATHON_EVENT,
        f"{MARATHON_API}/Cracovia_Maraton_HandBike",
        MARATHON_M,
    ),
    Race(
        "Cracovia Maraton Rim Push i Active Wheelchair",
        CATEGORY_WHEELCHAIR,
        MARATHON_EVENT,
        f"{MARATHON_API}/Cracovia_Maraton_Rim_Push_i_Active_Wheelchair",
        MARATHON_M,
    ),
    Race(
        "Cracovia Maraton Rim Push",
        CATEGORY_WHEELCHAIR,
        MARATHON_EVENT,
        f"{MARATHON_API}/Cracovia_Maraton_Rim_Push",
        MARATHON_M,
    ),
    Race(
        "Cracovia Półmaraton Królewski",
        CATEGORY_RUN,
        "Cracovia Półmaraton Królewski",
        "opendata-sport-cracovia-polmaraton/v1/Cracovia_Polmaraton",
        21097,
    ),
    Race("Bieg Nocny", CATEGORY_RUN, "Bieg Nocny", "opendata-sport-bieg-nocny/v1/Bieg_Nocny", 10000),
    Race(
        "Bieg Trzech Kopców",
        CATEGORY_RUN,
        "Bieg Trzech Kopców",
        "opendata-bieg-trzech-kopcow-uczestnicy-i-wyniki/v1/bieg-trzech-kopcow",
        13000,
    ),
    Race(
        "Krakowska Piątka",
        CATEGORY_RUN,
        "Krakowska Piątka",
        "opendata-sport-krakowska-piatka/v1/Krakowska_Piatka",
        5000,
    ),
    Race(
        "Krakowski Bieg Kobiet",
        CATEGORY_RUN,
        "Krakowski Bieg Kobiet",
        "opendata-sport-krakowski-bieg-kobiet/v1/Krakowski_Bieg_Kobiet",
        is_women_only=True,
    ),
)

CONTINENT_BY_COUNTRY = {
    "Algieria": "Afryka",
    "Egipt": "Afryka",
    "Etiopia": "Afryka",
    "Kenia": "Afryka",
    "Tanzania": "Afryka",
    "Białoruś": "Europa",
    "Bośnia i Hercegowina": "Europa",
    "Czechy": "Europa",
    "Francja": "Europa",
    "Litwa": "Europa",
    "Łotwa": "Europa",
    "Mołdawia": "Europa",
    "Polska": "Europa",
    "Rosja": "Europa",
    "Słowacja": "Europa",
    "Ukraina": "Europa",
    "Węgry": "Europa",
}
