"""Aplikacja: Analiza frekwencji krakowskich imprez biegowych. Uruchomienie: uv run streamlit run app.py

Każda zakładka zaczyna się od zdania z wnioskiem, liczonego z wybranych danych, pod nim jest jeden główny wykres.
"""

import html

import streamlit as st

from biegi import charts
from biegi.analysis import (
    BASELINE_YEAR,
    MIN_EDITIONS_FOR_GROWTH,
    UNKNOWN_COUNTRY,
    attendance_by_year,
    format_time,
    growing_races,
    latest_vs_baseline,
    load_tables,
    repeat_winners,
    time_trend_s_per_year,
    totals_by_year,
    wins_by_country,
    women_share_by_race,
    women_share_by_year,
    women_share_in_year,
)
from biegi.sources import CATEGORY_RUN, DATABASE_PATH

CLASSIFICATION_OPTIONS = {"Wszyscy": ("K", "M"), "Kobiety": ("K",), "Mężczyźni": ("M",)}
DEFAULT_TIMES_RACE = "Cracovia Maraton"
TOP_COUNTRIES = 8
TOP_WINNERS = 8
LEADING_COUNTRIES = 2

st.set_page_config(
    page_title="Krakowskie imprezy biegowe", page_icon="🏃", layout="wide", initial_sidebar_state="collapsed"
)

STYLE = """
<style>
.block-container { padding-top: 2.5rem; max-width: 1280px; }
h1 { font-size: 2.4rem !important; letter-spacing: -0.01em; }
.lead { color: #6b7280; font-size: 1.05rem; margin-top: -0.6rem; margin-bottom: 1.6rem; }
.kpis { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-bottom: 1.8rem; }
.kpi { border: 1px solid #e5e7eb; border-top: 4px solid #1e4e79; padding: 16px 20px; background: #fff; }
.kpi.accent { border-top-color: #c2410c; }
.kpi .value { font-size: 2.2rem; font-weight: 700; color: #14213d; line-height: 1.1; }
.kpi .label { color: #4a5568; font-size: 0.95rem; margin-top: 6px; line-height: 1.35; }
.insight { font-size: 1.75rem; font-weight: 700; color: #14213d; line-height: 1.3; margin: 0.6rem 0 0.2rem; }
.insight em { font-style: normal; color: #c2410c; }
.how { color: #6b7280; font-size: 0.95rem; margin-bottom: 0.6rem; }
.chart-title { font-weight: 600; color: #14213d; margin: 0.4rem 0 0; }
@media (max-width: 900px) { .kpis { grid-template-columns: repeat(2, 1fr); } }
</style>
"""


@st.cache_data
def load_data():
    if not DATABASE_PATH.exists():
        from biegi.etl import run_etl  # w przeglądarce baza jest gotowa; ETL tylko lokalnie

        run_etl()
    return load_tables()


def number(value):
    return f"{value:,.0f}".replace(",", " ")


def decimal(value, digits=1):
    return f"{value:.{digits}f}".replace(".", ",")


def insight(text, how=None):
    st.markdown(f'<div class="insight">{text}</div>', unsafe_allow_html=True)
    if how:
        st.markdown(f'<div class="how">{html.escape(how)}</div>', unsafe_allow_html=True)


def chart_title(text):
    st.markdown(f'<div class="chart-title">{html.escape(text)}</div>', unsafe_allow_html=True)


def accent(text):
    return f"<em>{html.escape(str(text))}</em>"


def show_kpis(yearly, totals, wins):
    first_year, last_year = int(totals["rok"].iloc[0]), int(totals["rok"].iloc[-1])
    first, last = totals.iloc[0], totals.iloc[-1]
    biggest = yearly[yearly["rok"] == last_year].sort_values("uczestnicy").iloc[-1]
    share_last = women_share_in_year(yearly, last_year)
    share_first = women_share_in_year(yearly, first_year)
    countries = wins_by_country(wins)

    cards = [
        ("accent", number(last["uczestnicy"]), f"uczestników w {last_year} r. ({number(first['uczestnicy'])} w {first_year} r.)"),
        ("", number(biggest["uczestnicy"]), f"największy bieg w {last_year} r.: {biggest['bieg']}"),
        ("", "–" if share_last is None else f"{decimal(share_last)}%",
         f"kobiet w {last_year} r." + ("" if share_first is None else f" ({decimal(share_first)}% w {first_year} r.)")),
        ("", "–" if countries.empty else countries.iloc[0]["kraj"],
         "brak zwycięzców" if countries.empty else f"najwięcej zwycięstw: {countries.iloc[0]['zwyciestwa']} z {len(wins)}"),
    ]
    blocks = "".join(
        f'<div class="kpi {kind}"><div class="value">{html.escape(value)}</div>'
        f'<div class="label">{html.escape(label)}</div></div>'
        for kind, value, label in cards
    )
    st.markdown(f'<div class="kpis">{blocks}</div>', unsafe_allow_html=True)


def show_attendance(yearly, totals):
    first, last = totals.iloc[0], totals.iloc[-1]
    first_year, last_year = int(first["rok"]), int(last["rok"])
    ratio = last["uczestnicy"] / first["uczestnicy"]
    insight(
        f"W {last_year} r. wystartowało {accent(number(last['uczestnicy']))} osób – "
        f"{accent(decimal(ratio, 0) + ' razy')} więcej niż w {first_year} r.",
        "Suma uczestników wszystkich wybranych biegów. W latach 2020–2021 biegi prawie się nie odbywały.",
    )
    left, right = st.columns([3, 2], gap="large")
    with left:
        chart_title("Uczestnicy w kolejnych latach")
        st.plotly_chart(charts.totals_chart(totals), use_container_width=True)
    with right:
        latest = yearly[yearly["rok"] == last_year]
        chart_title(f"Który bieg jest największy ({last_year} r.)")
        st.plotly_chart(
            charts.ranking_chart(latest, "bieg", "uczestnicy", number), use_container_width=True
        )


def show_women(yearly):
    shares = women_share_by_race(yearly)
    by_year = women_share_by_year(yearly)
    if shares.empty:
        st.info("Wybrane biegi nie mają osobnych liczb kobiet i mężczyzn.")
        return
    first, last = by_year.iloc[0], by_year.iloc[-1]
    leader = shares.iloc[-1]
    insight(
        f"Udział kobiet wzrósł z {accent(decimal(first['udzial_kobiet_proc']) + '%')} w {int(first['rok'])} r. "
        f"do {accent(decimal(last['udzial_kobiet_proc']) + '%')} w {int(last['rok'])} r.",
        f"Najwięcej kobiet startuje w biegu „{leader['bieg']}”. Szary punkt to pierwsza edycja biegu, kolorowy – ostatnia. "
        "Bieg tylko dla kobiet nie jest wliczany.",
    )
    left, right = st.columns([3, 2], gap="large")
    with left:
        chart_title("Udział kobiet w pierwszej i ostatniej edycji każdego biegu")
        st.plotly_chart(charts.women_dumbbell_chart(shares), use_container_width=True)
    with right:
        chart_title("Udział kobiet we wszystkich biegach razem")
        st.plotly_chart(charts.women_share_line(by_year), use_container_width=True)


def show_winners(wins):
    if wins.empty:
        st.info("Brak zwycięzców dla wybranych filtrów.")
        return
    countries = wins_by_country(wins)
    leaders = countries.head(LEADING_COUNTRIES)
    leaders_share = leaders["zwyciestwa"].sum() / len(wins) * 100
    names = " i ".join(leaders["kraj"])
    insight(
        f"{accent(names)} mają razem {accent(decimal(leaders_share, 0) + '%')} wszystkich zwycięstw",
        f"{len(wins)} zwycięstw w wybranych biegach i latach.",
    )
    left, right = st.columns([2, 3], gap="large")
    with left:
        chart_title("Zwycięstwa według kraju")
        top = countries[countries["kraj"] != UNKNOWN_COUNTRY].head(TOP_COUNTRIES)
        st.plotly_chart(
            charts.ranking_chart(top, "kraj", "zwyciestwa", number, highlight_top=LEADING_COUNTRIES),
            use_container_width=True,
        )
    with right:
        chart_title("Kto wygrywał najczęściej")
        table = repeat_winners(wins).head(TOP_WINNERS)
        table = table.assign(ostatnio=table["lata"].str.split(", ").str[-1])[["zawodnik", "kraj", "zwyciestwa", "ostatnio"]]
        table = table.rename(
            columns={"zawodnik": "Zawodnik", "kraj": "Kraj", "zwyciestwa": "Zwycięstwa", "ostatnio": "Ostatnie zwycięstwo"}
        )
        st.dataframe(table, hide_index=True, use_container_width=True)


TREND_WORDS = {"K": ("zwyciężczynie", "szybsze", "wolniejsze"), "M": ("zwycięzcy", "szybsi", "wolniejsi")}


def trend_phrase(trend, classification):
    if trend is None:
        return None
    label, faster, slower = TREND_WORDS[classification]
    direction = faster if trend < 0 else slower
    return f"{label} są {direction} o {accent(decimal(abs(trend), 0) + ' s')} na rok"


def show_times(wins):
    timed = wins.dropna(subset=["czas_s"])
    if timed.empty:
        st.info("Brak czasów zwycięzców dla wybranych filtrów.")
        return
    races = sorted(timed["bieg"].unique())
    default = races.index(DEFAULT_TIMES_RACE) if DEFAULT_TIMES_RACE in races else 0
    race = st.selectbox("Bieg", races, index=default)
    race_wins = timed[timed["bieg"] == race]
    distances = sorted(race_wins["dystans_m"].unique())
    if len(distances) > 1:
        distance = st.selectbox("Dystans", distances, format_func=lambda metres: f"{number(metres)} m")
        race_wins = race_wins[race_wins["dystans_m"] == distance]

    phrases = [
        trend_phrase(time_trend_s_per_year(rows), classification)
        for classification, rows in sorted(race_wins.groupby("klasyfikacja"), key=lambda item: item[0])
    ]
    phrases = [phrase for phrase in phrases if phrase]
    sentence = ", a ".join(phrases) if phrases else "Za mało edycji, żeby wyznaczyć trend"
    insight(sentence[0].upper() + sentence[1:], "Linia to trend (regresja liniowa). Wyżej na wykresie znaczy szybciej.")
    st.plotly_chart(charts.times_chart(race_wins), use_container_width=True)


def show_pandemic(editions):
    latest = latest_vs_baseline(editions)
    if latest.empty:
        st.info(f"Żaden z wybranych biegów nie odbył się w {BASELINE_YEAR} r. i później, więc nie ma z czym porównać.")
        return
    above = int((latest["proc_poziomu_2019"] >= 100).sum())
    best = latest.iloc[-1]
    held = editions[(editions["czy_odbyla_sie"] == 1) & editions["rok"].isin([2020, 2021])]
    held_text = {
        year: ", ".join(sorted(held.loc[held["rok"] == year, "bieg"].unique())) or "żaden"
        for year in (2020, 2021)
    }
    insight(
        f"{accent(f'{above} z {len(latest)}')} biegów ma dziś więcej uczestników niż przed pandemią",
        f"Odbyły się w 2020 r.: {held_text[2020]}. W 2021 r.: {held_text[2021]}.",
    )
    chart_title(f"Ostatnia edycja jako procent edycji z {BASELINE_YEAR} r.")
    st.plotly_chart(charts.covid_chart(latest), use_container_width=True)
    st.caption(f"Największy wzrost: {best['bieg']}, {decimal(best['proc_poziomu_2019'], 0)}% poziomu z {BASELINE_YEAR} r.")


def show_growth(editions):
    growth = growing_races(editions)
    if growth.empty:
        st.info(f"Żaden z wybranych biegów nie ma co najmniej {MIN_EDITIONS_FOR_GROWTH} edycji.")
        return
    best = growth.iloc[-1]
    insight(
        f"Najszybciej rośnie {accent(best['bieg'])}: średnio {accent('+' + decimal(best['sredni_wzrost_roczny_proc'], 0) + '%')} rocznie",
        f"Średni roczny wzrost frekwencji od pierwszej do ostatniej edycji. "
        f"Tylko biegi z co najmniej {MIN_EDITIONS_FOR_GROWTH} edycjami.",
    )
    chart_title("Średni roczny wzrost frekwencji")
    st.plotly_chart(
        charts.ranking_chart(
            growth, "bieg", "sredni_wzrost_roczny_proc", lambda value: f"+{decimal(value, 0)}%", highlight_top=1
        ),
        use_container_width=True,
    )


def main():
    st.markdown(STYLE, unsafe_allow_html=True)
    all_editions, all_wins = load_data()

    race_names = sorted(all_editions["bieg"].unique())
    running_races = sorted(all_editions.loc[all_editions["kategoria"] == CATEGORY_RUN, "bieg"].unique())
    first_year, last_year = int(all_editions["rok"].min()), int(all_editions["rok"].max())

    with st.sidebar:
        st.header("Filtry")
        chosen_races = st.multiselect("Biegi", race_names, default=running_races)
        year_from, year_to = st.slider("Lata", first_year, last_year, (first_year, last_year))
        classification = st.radio("Klasyfikacja zwycięzców", list(CLASSIFICATION_OPTIONS))

    st.title("Krakowskie imprezy biegowe 2002–2026")
    st.markdown(
        '<p class="lead">Frekwencja, kobiety, zwycięzcy i czasy w 12 biegach. '
        "Dane: portal Otwarte Dane Kraków. Filtry są w panelu po lewej (strzałka w lewym górnym rogu).</p>",
        unsafe_allow_html=True,
    )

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
    totals = totals_by_year(editions)

    show_kpis(yearly, totals, wins)
    tabs = st.tabs(["Frekwencja", "Kobiety", "Zwycięzcy", "Czasy", "Pandemia", "Wzrost biegów"])
    with tabs[0]:
        show_attendance(yearly, totals)
    with tabs[1]:
        show_women(yearly)
    with tabs[2]:
        show_winners(wins)
    with tabs[3]:
        show_times(wins)
    with tabs[4]:
        show_pandemic(editions)
    with tabs[5]:
        show_growth(editions)


main()
