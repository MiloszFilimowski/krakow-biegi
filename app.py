"""Aplikacja: Analiza frekwencji krakowskich imprez biegowych. Uruchomienie: uv run streamlit run app.py"""

import streamlit as st

from biegi import charts
from biegi.analysis import (
    BASELINE_YEAR,
    attendance_by_year,
    covid_recovery,
    format_time,
    load_tables,
    race_growth,
    race_shares,
    repeat_winners,
    time_trend_s_per_year,
    wins_by_country,
)
from biegi.etl import run_etl
from biegi.sources import CATEGORY_RUN, DATABASE_PATH

NON_BREAKING_SPACE = " "
CLASSIFICATION_OPTIONS = {"Wszyscy": ("K", "M"), "Kobiety": ("K",), "Mężczyźni": ("M",)}
CLASSIFICATION_LABELS = {"K": "kobiety", "M": "mężczyźni"}

st.set_page_config(page_title="Krakowskie imprezy biegowe", page_icon="🏃", layout="wide")


@st.cache_data
def load_data():
    if not DATABASE_PATH.exists():
        run_etl()
    return load_tables()


def format_number(value):
    return f"{value:,.0f}".replace(",", NON_BREAKING_SPACE)


def format_percent(value, with_sign=False):
    text = f"{value:+.1f}" if with_sign else f"{value:.1f}"
    return text.replace(".", ",") + "%"


def show_summary(yearly):
    total, editions_count = yearly["uczestnicy"].sum(), len(yearly)
    record = yearly.loc[yearly["uczestnicy"].idxmax()]
    last_year = yearly[yearly["rok"] == yearly["rok"].max()]
    women_share = last_year["kobiety"].sum() / last_year["uczestnicy"].sum() * 100

    columns = st.columns(4)
    columns[0].metric("Uczestnicy łącznie", format_number(total))
    columns[1].metric("Odbyte edycje", editions_count)
    columns[2].metric("Rekord frekwencji", format_number(record["uczestnicy"]))
    columns[2].caption(f"{record['bieg']} {record['rok']}")
    columns[3].metric(f"Udział kobiet w {last_year['rok'].iloc[0]} r.", format_percent(women_share))


def show_attendance(yearly):
    st.plotly_chart(charts.attendance_chart(yearly), use_container_width=True)
    st.subheader("Zmiana do poprzedniej edycji")
    st.plotly_chart(charts.yearly_change_chart(yearly), use_container_width=True)


def show_gender(yearly):
    st.plotly_chart(charts.women_share_chart(yearly), use_container_width=True)
    st.subheader("Kobiety i mężczyźni łącznie")
    st.plotly_chart(charts.gender_chart(yearly), use_container_width=True)


def show_winners(wins):
    if wins.empty:
        st.info("Brak zwycięzców dla wybranych filtrów.")
        return
    left, right = st.columns(2)
    with left:
        st.subheader("Zwycięstwa według kraju")
        st.plotly_chart(charts.countries_chart(wins_by_country(wins)), use_container_width=True)
    with right:
        st.subheader("Zawodnicy z więcej niż jednym zwycięstwem")
        table = repeat_winners(wins).rename(
            columns={"zawodnik": "Zawodnik", "kraj": "Kraj", "zwyciestwa": "Zwycięstwa", "biegi": "Biegi", "lata": "Lata"}
        )
        st.dataframe(table, hide_index=True, use_container_width=True, height=charts.CHART_HEIGHT)


def show_times(wins):
    timed = wins.dropna(subset=["czas_s"])
    if timed.empty:
        st.info("Brak czasów zwycięzców dla wybranych filtrów.")
        return
    options = timed[["bieg", "dystans_m"]].drop_duplicates().sort_values(["bieg", "dystans_m"])
    labels = [f"{row.bieg} ({format_number(row.dystans_m)} m)" for row in options.itertuples()]
    chosen = st.selectbox("Bieg", range(len(labels)), format_func=lambda index: labels[index])
    race = options.iloc[chosen]
    race_wins = timed[(timed["bieg"] == race["bieg"]) & (timed["dystans_m"] == race["dystans_m"])]

    columns = st.columns(len(race_wins["klasyfikacja"].unique()) * 2)
    for index, (classification, rows) in enumerate(race_wins.groupby("klasyfikacja")):
        best = rows.loc[rows["czas_s"].idxmin()]
        trend = time_trend_s_per_year(rows)
        label = CLASSIFICATION_LABELS[classification]
        columns[index * 2].metric(f"Rekord – {label}", format_time(best["czas_s"]))
        columns[index * 2].caption(f"{best['zawodnik']} {best['rok']}")
        trend_text = "za mało danych" if trend is None else f"{trend:+.1f} s na rok".replace(".", ",")
        columns[index * 2 + 1].metric(f"Trend – {label}", trend_text)
    st.plotly_chart(charts.times_chart(race_wins), use_container_width=True)


def show_covid(editions):
    recovery = covid_recovery(editions)
    if recovery.empty:
        st.info(f"Żaden z wybranych biegów nie odbył się w {BASELINE_YEAR} r., więc nie ma z czym porównać.")
        return
    st.plotly_chart(charts.covid_chart(recovery), use_container_width=True)
    not_held = editions[(editions["czy_odbyla_sie"] == 0) & editions["rok"].between(2020, 2021)]
    missing = not_held.groupby("rok")["bieg"].apply(lambda races: ", ".join(sorted(set(races))))
    for year, races in missing.items():
        st.write(f"**{year}** – nie odbyły się: {races}.")


def show_comparison(editions):
    st.plotly_chart(charts.shares_chart(race_shares(editions)), use_container_width=True)
    st.subheader("Tempo wzrostu")
    growth = race_growth(editions).rename(
        columns={
            "bieg": "Bieg",
            "pierwszy_rok": "Pierwszy rok",
            "uczestnicy_na_poczatku": "Uczestnicy na początku",
            "ostatni_rok": "Ostatni rok",
            "uczestnicy_na_koncu": "Uczestnicy na końcu",
            "sredni_wzrost_roczny_proc": "Średni wzrost roczny (%)",
        }
    )
    st.dataframe(
        growth,
        hide_index=True,
        use_container_width=True,
        column_config={"Średni wzrost roczny (%)": st.column_config.NumberColumn(format="%.1f")},
    )


def main():
    all_editions, all_wins = load_data()
    st.title("Analiza frekwencji krakowskich imprez biegowych")
    st.caption("Dane: portal Otwarte Dane Kraków, Zarząd Infrastruktury Sportowej w Krakowie.")

    race_names = sorted(all_editions["bieg"].unique())
    running_races = sorted(all_editions.loc[all_editions["kategoria"] == CATEGORY_RUN, "bieg"].unique())
    first_year, last_year = int(all_editions["rok"].min()), int(all_editions["rok"].max())

    with st.sidebar:
        st.header("Filtry")
        chosen_races = st.multiselect("Biegi", race_names, default=running_races)
        year_from, year_to = st.slider("Lata", first_year, last_year, (first_year, last_year))
        classification = st.radio("Klasyfikacja zwycięzców", list(CLASSIFICATION_OPTIONS))

    editions = all_editions[all_editions["bieg"].isin(chosen_races) & all_editions["rok"].between(year_from, year_to)]
    wins = all_wins[
        all_wins["bieg"].isin(chosen_races)
        & all_wins["rok"].between(year_from, year_to)
        & all_wins["klasyfikacja"].isin(CLASSIFICATION_OPTIONS[classification])
    ]
    yearly = attendance_by_year(editions)
    if yearly.empty:
        st.warning("Dla wybranych filtrów nie ma żadnej odbytej edycji. Wybierz inne biegi albo szerszy zakres lat.")
        return

    show_summary(yearly)
    tabs = st.tabs(["Frekwencja", "Kobiety i mężczyźni", "Zwycięzcy", "Czasy", "COVID-19", "Porównanie biegów"])
    with tabs[0]:
        show_attendance(yearly)
    with tabs[1]:
        show_gender(yearly)
    with tabs[2]:
        show_winners(wins)
    with tabs[3]:
        show_times(wins)
    with tabs[4]:
        show_covid(editions)
    with tabs[5]:
        show_comparison(editions)


main()
