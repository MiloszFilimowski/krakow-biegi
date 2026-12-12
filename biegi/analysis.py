"""Analiza: odczyt danych z bazy i obliczanie miar pokazywanych w aplikacji."""

import sqlite3

import numpy as np
import pandas as pd

from biegi.sources import DATABASE_PATH

BASELINE_YEAR = 2019
PERCENT = 100
SECONDS_PER_MINUTE = 60
SECONDS_PER_HOUR = 3600
UNKNOWN_COUNTRY = "brak danych"

EDITIONS_SQL = """
SELECT b.nazwa AS bieg, k.nazwa AS kategoria, e.rok, e.numer_edycji, e.nazwa_wydarzenia, e.dystans_m,
       e.czy_odbyla_sie, e.uczestnicy, e.mezczyzni, e.kobiety
FROM edycja e
JOIN bieg b ON b.id_biegu = e.id_biegu
JOIN kategoria k ON k.id_kategorii = b.id_kategorii
ORDER BY b.nazwa, e.rok, e.dystans_m
"""

WINS_SQL = """
SELECT b.nazwa AS bieg, e.rok, e.dystans_m, w.klasyfikacja, z.imie_nazwisko AS zawodnik,
       kr.nazwa AS kraj, kr.kontynent, w.czas_s
FROM zwyciestwo w
JOIN edycja e ON e.id_edycji = w.id_edycji
JOIN bieg b ON b.id_biegu = e.id_biegu
JOIN zawodnik z ON z.id_zawodnika = w.id_zawodnika
LEFT JOIN kraj kr ON kr.id_kraju = z.id_kraju
ORDER BY b.nazwa, e.rok, w.klasyfikacja
"""


def load_tables(database_path=DATABASE_PATH):
    connection = sqlite3.connect(database_path)
    try:
        return pd.read_sql_query(EDITIONS_SQL, connection), pd.read_sql_query(WINS_SQL, connection)
    finally:
        connection.close()


def format_time(seconds):
    hours, rest = divmod(int(seconds), SECONDS_PER_HOUR)
    minutes, secs = divmod(rest, SECONDS_PER_MINUTE)
    return f"{hours}:{minutes:02d}:{secs:02d}" if hours else f"{minutes}:{secs:02d}"


def attendance_by_year(editions):
    """Jeden wiersz na bieg i rok, tylko odbyte edycje. Zmiana liczona do poprzedniej odbytej edycji."""
    held = editions[(editions["czy_odbyla_sie"] == 1) & editions["uczestnicy"].notna()]
    yearly = (
        held.groupby(["bieg", "rok"], as_index=False)[["uczestnicy", "mezczyzni", "kobiety"]]
        .sum(min_count=1)
        .sort_values(["bieg", "rok"])
    )
    yearly["zmiana_proc"] = yearly.groupby("bieg")["uczestnicy"].pct_change() * PERCENT
    yearly["udzial_kobiet_proc"] = yearly["kobiety"] / yearly["uczestnicy"] * PERCENT
    return yearly.reset_index(drop=True)


def covid_recovery(editions):
    """Frekwencja od 2019 r. jako procent poziomu z 2019 r. Tylko biegi, które odbyły się w 2019 r."""
    yearly = attendance_by_year(editions)
    baseline = yearly[yearly["rok"] == BASELINE_YEAR].set_index("bieg")["uczestnicy"]
    recovery = yearly[(yearly["rok"] >= BASELINE_YEAR) & yearly["bieg"].isin(baseline.index)].copy()
    baseline_participants = recovery["bieg"].map(baseline).astype(float)
    recovery["proc_poziomu_2019"] = recovery["uczestnicy"] / baseline_participants * PERCENT
    return recovery[["bieg", "rok", "uczestnicy", "proc_poziomu_2019"]].reset_index(drop=True)


def race_shares(editions):
    yearly = attendance_by_year(editions)
    yearly["udzial_proc"] = yearly["uczestnicy"] / yearly.groupby("rok")["uczestnicy"].transform("sum") * PERCENT
    return yearly[["bieg", "rok", "uczestnicy", "udzial_proc"]]


def race_growth(editions):
    """Średni roczny wzrost frekwencji między pierwszą a ostatnią edycją biegu."""
    yearly = attendance_by_year(editions)
    first = yearly.groupby("bieg").first()
    last = yearly.groupby("bieg").last()
    growth = pd.DataFrame(
        {
            "pierwszy_rok": first["rok"],
            "uczestnicy_na_poczatku": first["uczestnicy"],
            "ostatni_rok": last["rok"],
            "uczestnicy_na_koncu": last["uczestnicy"],
        }
    )
    years = growth["ostatni_rok"] - growth["pierwszy_rok"]
    ratio = growth["uczestnicy_na_koncu"] / growth["uczestnicy_na_poczatku"]
    growth["sredni_wzrost_roczny_proc"] = np.where(
        years > 0, (ratio ** (1 / years.where(years > 0)) - 1) * PERCENT, np.nan
    )
    return growth.reset_index().sort_values("sredni_wzrost_roczny_proc", ascending=False)


def wins_by_country(wins):
    countries = wins.assign(
        kraj=wins["kraj"].fillna(UNKNOWN_COUNTRY), kontynent=wins["kontynent"].fillna(UNKNOWN_COUNTRY)
    )
    counted = countries.groupby(["kraj", "kontynent"], as_index=False).size()
    return counted.rename(columns={"size": "zwyciestwa"}).sort_values(
        ["zwyciestwa", "kraj"], ascending=[False, True]
    )


def repeat_winners(wins):
    grouped = wins.groupby(["zawodnik", "kraj"], dropna=False)
    result = grouped.agg(
        zwyciestwa=("rok", "size"),
        biegi=("bieg", lambda races: ", ".join(sorted(set(races)))),
        lata=("rok", lambda years: ", ".join(str(year) for year in sorted(set(years)))),
    ).reset_index()
    result = result[result["zwyciestwa"] > 1]
    return result.sort_values(["zwyciestwa", "zawodnik"], ascending=[False, True]).reset_index(drop=True)


def time_trend_s_per_year(wins):
    """Nachylenie prostej dopasowanej do czasów zwycięzców: o ile sekund zmienia się czas co rok."""
    timed = wins.dropna(subset=["czas_s"])
    if timed["rok"].nunique() < 2:
        return None
    slope, _ = np.polyfit(timed["rok"].astype(float), timed["czas_s"].astype(float), 1)
    return float(slope)


MIN_EDITIONS_FOR_GROWTH = 5


def totals_by_year(editions):
    """Suma uczestników wszystkich wybranych biegów w każdym roku, w którym coś się odbyło."""
    yearly = attendance_by_year(editions)
    totals = yearly.groupby("rok", as_index=False)[["uczestnicy", "kobiety", "mezczyzni"]].sum()
    return totals.assign(liczba_biegow=yearly.groupby("rok").size().to_numpy())


def mixed_races(yearly):
    """Edycje z mężczyznami i kobietami: bieg tylko dla kobiet zawyżałby udział kobiet."""
    return yearly[yearly["mezczyzni"] > 0]


def women_share_in_year(yearly, year):
    mixed = mixed_races(yearly)
    rows = mixed[mixed["rok"] == year]
    if rows.empty:
        return None
    return float(rows["kobiety"].sum() / rows["uczestnicy"].sum() * PERCENT)


def women_share_by_race(yearly):
    """Udział kobiet w pierwszej i ostatniej edycji każdego biegu (tylko biegi z kobietami i mężczyznami)."""
    mixed = mixed_races(yearly).dropna(subset=["udzial_kobiet_proc"])
    first = mixed.groupby("bieg").first()
    last = mixed.groupby("bieg").last()
    shares = pd.DataFrame(
        {
            "pierwszy_rok": first["rok"],
            "udzial_na_poczatku": first["udzial_kobiet_proc"],
            "ostatni_rok": last["rok"],
            "udzial_na_koncu": last["udzial_kobiet_proc"],
        }
    )
    return shares.reset_index().sort_values("udzial_na_koncu")


def latest_vs_baseline(editions):
    """Ostatnia edycja każdego biegu jako procent edycji z 2019 r. Tylko biegi, które odbyły się w 2019 r."""
    recovery = covid_recovery(editions)
    latest = recovery.sort_values("rok").groupby("bieg").last().reset_index()
    return latest[latest["rok"] > BASELINE_YEAR].sort_values("proc_poziomu_2019")


def growing_races(editions, min_editions=MIN_EDITIONS_FOR_GROWTH):
    """Średni roczny wzrost tylko dla biegów z dłuższą historią: przy 2–3 edycjach wynik nic nie mówi."""
    yearly = attendance_by_year(editions)
    counts = yearly.groupby("bieg").size()
    long_running = counts[counts >= min_editions].index
    growth = race_growth(editions)
    return growth[growth["bieg"].isin(long_running)].sort_values("sredni_wzrost_roczny_proc")


def women_share_by_year(yearly):
    """Udział kobiet we wszystkich biegach z kobietami i mężczyznami razem, rok po roku."""
    totals = mixed_races(yearly).groupby("rok", as_index=False)[["uczestnicy", "kobiety"]].sum()
    return totals.assign(udzial_kobiet_proc=totals["kobiety"] / totals["uczestnicy"] * PERCENT)


def latest_change(series_by_year):
    """Ostatnia wartość, rok i zmiana do poprzedniego roku z danymi (lata bez biegu są pomijane)."""
    values = series_by_year.dropna().sort_index()
    if values.empty:
        return None
    last_year, last = int(values.index[-1]), float(values.iloc[-1])
    if len(values) < 2:
        return {"rok": last_year, "wartosc": last, "poprzedni_rok": None, "zmiana": None}
    previous_year, previous = int(values.index[-2]), float(values.iloc[-2])
    return {"rok": last_year, "wartosc": last, "poprzedni_rok": previous_year, "zmiana": last - previous}
