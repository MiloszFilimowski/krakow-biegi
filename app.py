"""Aplikacja: Analiza frekwencji krakowskich imprez biegowych. Uruchomienie: uv run streamlit run app.py

Dashboard na jednym ekranie: filtry u góry, wskaźniki, siatka wykresów. Kliknięcie biegu w rankingu (albo wybór
w polu „Wyróżniony bieg”) wyróżnia go na wszystkich wykresach, a wskaźniki liczą się tylko dla niego.
"""

import html

import streamlit as st

from biegi import charts
from biegi.analysis import (
    BASELINE_YEAR,
    UNKNOWN_COUNTRY,
    attendance_by_year,
    growing_races,
    latest_change,
    latest_vs_baseline,
    load_tables,
    repeat_winners,
    time_trend_s_per_year,
    totals_by_year,
    wins_by_country,
    women_share_by_race,
    women_share_by_year,
)
from biegi.sources import CATEGORY_RUN, DATABASE_PATH

ALL_RACES = "Wszystkie biegi"
FOCUS_KEY = "focus"
RANKING_KEY = "ranking_chart"
CLASSIFICATION_OPTIONS = {"Wszyscy": ("K", "M"), "Kobiety": ("K",), "Mężczyźni": ("M",)}
DEFAULT_TIMES_RACE = "Cracovia Maraton"
TOP_COUNTRIES = 8
TOP_WINNERS = 10
LEADING_COUNTRIES = 2
NO_TOOLBAR = {"displayModeBar": False}

st.set_page_config(page_title="Krakowskie imprezy biegowe", page_icon="🏃", layout="wide")

STYLE = """
<style>
.block-container { padding-top: 1.6rem; padding-bottom: 2rem; max-width: 1400px; }
h1 { font-size: 1.6rem !important; margin-bottom: 0 !important; }
.source { color: #6b7280; font-size: 0.85rem; margin-bottom: 0.6rem; }
.kpis { display: grid; grid-template-columns: repeat(5, 1fr); gap: 12px; margin: 0.4rem 0 0.8rem; }
.kpi { border: 1px solid #e5e7eb; border-radius: 6px; padding: 12px 14px; background: #fff; }
.kpi .label { color: #6b7280; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.04em; }
.kpi .value { font-size: 1.7rem; font-weight: 700; color: #14213d; line-height: 1.25; }
.kpi .note { font-size: 0.85rem; color: #4a5568; }
.kpi .up { color: #15803d; font-weight: 600; }
.kpi .down { color: #b91c1c; font-weight: 600; }
.visual-title { font-weight: 700; color: #14213d; font-size: 1rem; }
.visual-insight { color: #4a5568; font-size: 0.9rem; margin-bottom: 0.2rem; }
.visual-insight b { color: #c2410c; }
@media (max-width: 1000px) { .kpis { grid-template-columns: repeat(2, 1fr); } }
</style>
"""


@st.cache_data
def load_data():
    if not DATABASE_PATH.exists():
        from biegi.etl import run_etl  # baza jest w repozytorium; ETL uruchamia się tylko, gdy jej brak

        run_etl()
    return load_tables()


def number(value):
    return f"{value:,.0f}".replace(",", " ")


def decimal(value, digits=1):
    return f"{value:.{digits}f}".replace(".", ",")


def bold(value):
    return f"<b>{html.escape(str(value))}</b>"


def visual_header(title, insight):
    st.markdown(
        f'<div class="visual-title">{html.escape(title)}</div><div class="visual-insight">{insight}</div>',
        unsafe_allow_html=True,
    )


def change_note(change, unit, digits=0):
    if change is None or change["zmiana"] is None:
        return "brak poprzedniego roku"
    delta = change["zmiana"]
    kind, arrow = ("up", "▲") if delta >= 0 else ("down", "▼")
    return f'<span class="{kind}">{arrow} {decimal(abs(delta), digits)}{unit}</span> vs {change["poprzedni_rok"]}'


def kpi(label, value, note):
    return (
        f'<div class="kpi"><div class="label">{html.escape(label)}</div>'
        f'<div class="value">{html.escape(value)}</div><div class="note">{note}</div></div>'
    )


def show_kpis(yearly, wins):
    attendance = latest_change(yearly.groupby("rok")["uczestnicy"].sum())
    attendance_pct = None
    if attendance["zmiana"] is not None:
        previous = attendance["wartosc"] - attendance["zmiana"]
        attendance_pct = dict(attendance, zmiana=attendance["zmiana"] / previous * 100)
    women = latest_change(women_share_by_year(yearly).set_index("rok")["udzial_kobiet_proc"])
    record = yearly.loc[yearly["uczestnicy"].idxmax()]
    countries = wins_by_country(wins)
    countries = countries[countries["kraj"] != UNKNOWN_COUNTRY]

    cards = [
        kpi(f"Uczestnicy {attendance['rok']}", number(attendance["wartosc"]), change_note(attendance_pct, "%")),
        kpi(
            f"Udział kobiet {women['rok']}" if women else "Udział kobiet",
            "–" if women is None else f"{decimal(women['wartosc'])}%",
            "bieg tylko dla kobiet" if women is None else change_note(women, " pp", 1),
        ),
        kpi("Odbyte edycje", number(len(yearly)), f"{yearly['bieg'].nunique()} biegów, {yearly['rok'].nunique()} lat"),
        kpi("Rekord frekwencji", number(record["uczestnicy"]), html.escape(f"{record['bieg']}, {record['rok']}")),
        kpi(
            "Najwięcej zwycięstw",
            "–" if countries.empty else countries.iloc[0]["kraj"],
            "brak danych" if countries.empty else f"{countries.iloc[0]['zwyciestwa']} z {len(wins)} zwycięstw",
        ),
    ]
    st.markdown(f'<div class="kpis">{"".join(cards)}</div>', unsafe_allow_html=True)


def select_focus_from_chart():
    points = st.session_state[RANKING_KEY].selection.points
    st.session_state[FOCUS_KEY] = points[0]["y"] if points else ALL_RACES


def show_totals(yearly, totals, focus):
    first, last = totals.iloc[0], totals.iloc[-1]
    last_year = int(last["rok"])
    if focus:
        rows = yearly[yearly["bieg"] == focus]
        in_last_year = rows.loc[rows["rok"] == last_year, "uczestnicy"].sum()
        share = in_last_year / last["uczestnicy"] * 100
        insight = (
            f"{html.escape(focus)}: {bold(number(in_last_year))} osób w {last_year} r., "
            f"{bold(decimal(share, 0) + '%')} wszystkich uczestników"
        )
        figure = charts.totals_chart(totals, focus=(focus, rows))
    else:
        ratio = last["uczestnicy"] / first["uczestnicy"]
        insight = (
            f"{bold(number(last['uczestnicy']))} osób w {last_year} r., "
            f"{bold(decimal(ratio, 0) + ' razy')} więcej niż w {int(first['rok'])} r."
        )
        figure = charts.totals_chart(totals)
    visual_header("Uczestnicy w kolejnych latach", insight)
    st.plotly_chart(figure, use_container_width=True, config=NO_TOOLBAR)


def show_ranking(yearly, focus):
    last_year = int(yearly["rok"].max())
    latest = yearly[yearly["rok"] == last_year].groupby("bieg", as_index=False)["uczestnicy"].sum()
    leader = latest.sort_values("uczestnicy").iloc[-1]
    visual_header(
        f"Biegi według frekwencji ({last_year} r.)",
        f"Największy: {bold(leader['bieg'])}. Kliknij słupek, żeby wyróżnić bieg na całym ekranie.",
    )
    st.plotly_chart(
        charts.ranking_chart(latest, "bieg", "uczestnicy", charts.number, highlight=[focus or leader["bieg"]]),
        use_container_width=True,
        key=RANKING_KEY,
        on_select=select_focus_from_chart,
        selection_mode="points",
        config=NO_TOOLBAR,
    )


def show_women(yearly, focus):
    shares = women_share_by_race(yearly)
    if shares.empty:
        visual_header("Udział kobiet", "Wybrane biegi nie mają osobnych liczb kobiet i mężczyzn.")
        return
    if focus in set(shares["bieg"]):
        row = shares[shares["bieg"] == focus].iloc[0]
        insight = (
            f"{html.escape(focus)}: {bold(decimal(row['udzial_na_poczatku']) + '%')} w {int(row['pierwszy_rok'])} r. "
            f"→ {bold(decimal(row['udzial_na_koncu']) + '%')} w {int(row['ostatni_rok'])} r."
        )
    else:
        by_year = women_share_by_year(yearly)
        first, last = by_year.iloc[0], by_year.iloc[-1]
        insight = (
            f"Wszystkie biegi: {bold(decimal(first['udzial_kobiet_proc']) + '%')} w {int(first['rok'])} r. "
            f"→ {bold(decimal(last['udzial_kobiet_proc']) + '%')} w {int(last['rok'])} r."
        )
    visual_header("Udział kobiet: pierwsza (szary) i ostatnia edycja", insight)
    st.plotly_chart(charts.women_dumbbell_chart(shares, focus=focus), use_container_width=True, config=NO_TOOLBAR)


def show_countries(wins, focus):
    scoped = wins[wins["bieg"] == focus] if focus else wins
    countries = wins_by_country(scoped)
    countries = countries[countries["kraj"] != UNKNOWN_COUNTRY]
    if countries.empty:
        visual_header("Zwycięstwa według kraju", "Brak zwycięzców z podanym krajem dla wybranych filtrów.")
        return
    leaders = countries.head(LEADING_COUNTRIES)
    share = leaders["zwyciestwa"].sum() / len(scoped) * 100
    scope = f"{html.escape(focus)}: " if focus else ""
    visual_header(
        "Zwycięstwa według kraju",
        f"{scope}{bold(' i '.join(leaders['kraj']))} mają {bold(decimal(share, 0) + '%')} z {len(scoped)} zwycięstw",
    )
    top = countries.head(TOP_COUNTRIES)
    st.plotly_chart(
        charts.ranking_chart(top, "kraj", "zwyciestwa", charts.number, highlight=list(leaders["kraj"])),
        use_container_width=True,
        config=NO_TOOLBAR,
    )


TREND_WORDS = {"K": ("zwyciężczynie", "szybsze", "wolniejsze"), "M": ("zwycięzcy", "szybsi", "wolniejsi")}


def trend_phrase(trend, classification):
    if trend is None:
        return None
    label, faster, slower = TREND_WORDS[classification]
    return f"{label} {faster if trend < 0 else slower} o {bold(decimal(abs(trend), 0) + ' s')}/rok"


def show_times(wins, focus):
    timed = wins.dropna(subset=["czas_s"])
    races = set(timed["bieg"])
    race = focus if focus in races else (DEFAULT_TIMES_RACE if DEFAULT_TIMES_RACE in races else None)
    if race is None:
        visual_header("Czasy zwycięzców", "Brak czasów zwycięzców dla wybranych filtrów.")
        return
    rows = timed[timed["bieg"] == race]
    rows = rows[rows["dystans_m"] == rows["dystans_m"].value_counts().idxmax()]
    phrases = [
        trend_phrase(time_trend_s_per_year(group), classification)
        for classification, group in sorted(rows.groupby("klasyfikacja"), key=lambda item: item[0])
    ]
    phrases = [phrase for phrase in phrases if phrase] or ["za mało edycji na trend"]
    visual_header(f"Czasy zwycięzców: {race}", "Trend: " + ", ".join(phrases) + ". Wyżej znaczy szybciej.")
    st.plotly_chart(charts.times_chart(rows), use_container_width=True, config=NO_TOOLBAR)


def show_pandemic(editions, focus):
    latest = latest_vs_baseline(editions)
    if latest.empty:
        visual_header("Po pandemii", f"Żaden z wybranych biegów nie odbył się w {BASELINE_YEAR} r. i później.")
        return
    if focus in set(latest["bieg"]):
        value = latest.loc[latest["bieg"] == focus, "proc_poziomu_2019"].iloc[0]
        insight = f"{html.escape(focus)}: {bold(decimal(value, 0) + '%')} frekwencji z {BASELINE_YEAR} r."
    else:
        above = int((latest["proc_poziomu_2019"] >= 100).sum())
        insight = f"{bold(f'{above} z {len(latest)}')} biegów powyżej poziomu sprzed pandemii"
    visual_header(f"Ostatnia edycja jako % roku {BASELINE_YEAR}", insight)
    st.plotly_chart(charts.covid_chart(latest, focus=focus), use_container_width=True, config=NO_TOOLBAR)


def show_tables(yearly, wins, editions):
    with st.expander("Dane: edycje, zwycięzcy i tempo wzrostu"):
        left, right = st.columns(2, gap="medium")
        with left:
            st.markdown("**Edycje**")
            table = yearly.rename(
                columns={
                    "bieg": "Bieg", "rok": "Rok", "uczestnicy": "Uczestnicy", "mezczyzni": "Mężczyźni",
                    "kobiety": "Kobiety", "zmiana_proc": "Zmiana r/r (%)", "udzial_kobiet_proc": "Kobiety (%)",
                }
            )
            st.dataframe(
                table, hide_index=True, use_container_width=True, height=320,
                column_config={
                    "Rok": st.column_config.NumberColumn(format="%d"),
                    "Zmiana r/r (%)": st.column_config.NumberColumn(format="%.1f"),
                    "Kobiety (%)": st.column_config.NumberColumn(format="%.1f"),
                },
            )
            st.download_button("Pobierz CSV", table.to_csv(index=False).encode("utf-8"), "edycje.csv", "text/csv")
        with right:
            st.markdown("**Najczęstsi zwycięzcy**")
            winners = repeat_winners(wins).head(TOP_WINNERS)[["zawodnik", "kraj", "zwyciestwa", "lata"]]
            st.dataframe(
                winners.rename(columns={"zawodnik": "Zawodnik", "kraj": "Kraj", "zwyciestwa": "Zwycięstwa", "lata": "Lata"}),
                hide_index=True, use_container_width=True, height=200,
            )
            st.markdown("**Średni roczny wzrost frekwencji** (biegi z co najmniej 5 edycjami)")
            growth = growing_races(editions).sort_values("sredni_wzrost_roczny_proc", ascending=False)
            st.dataframe(
                growth[["bieg", "pierwszy_rok", "ostatni_rok", "sredni_wzrost_roczny_proc"]].rename(
                    columns={"bieg": "Bieg", "pierwszy_rok": "Od", "ostatni_rok": "Do", "sredni_wzrost_roczny_proc": "Wzrost (%/rok)"}
                ),
                hide_index=True, use_container_width=True,
                column_config={
                    "Od": st.column_config.NumberColumn(format="%d"),
                    "Do": st.column_config.NumberColumn(format="%d"),
                    "Wzrost (%/rok)": st.column_config.NumberColumn(format="%.1f"),
                },
            )


def show_filters(all_editions):
    race_names = sorted(all_editions["bieg"].unique())
    running = sorted(all_editions.loc[all_editions["kategoria"] == CATEGORY_RUN, "bieg"].unique())
    first_year, last_year = int(all_editions["rok"].min()), int(all_editions["rok"].max())
    with st.container(border=True):
        chosen = st.pills("Biegi", race_names, selection_mode="multi", default=running)
        years_column, classification_column, focus_column = st.columns([3, 2, 2], gap="large")
        with years_column:
            years = st.slider("Lata", first_year, last_year, (first_year, last_year))
        with classification_column:
            classification = st.segmented_control(
                "Zwycięzcy", list(CLASSIFICATION_OPTIONS), default="Wszyscy", selection_mode="single"
            )
        with focus_column:
            options = [ALL_RACES, *sorted(chosen)]
            if st.session_state.get(FOCUS_KEY) not in options:
                st.session_state[FOCUS_KEY] = ALL_RACES
            focus = st.selectbox("Wyróżniony bieg", options, key=FOCUS_KEY)
    return chosen, years, classification or "Wszyscy", None if focus == ALL_RACES else focus


def main():
    st.markdown(STYLE, unsafe_allow_html=True)
    all_editions, all_wins = load_data()
    st.title("Krakowskie imprezy biegowe")
    st.markdown(
        '<div class="source">12 biegów, 2002–2026. Źródło: portal Otwarte Dane Kraków '
        "(Zarząd Infrastruktury Sportowej w Krakowie).</div>",
        unsafe_allow_html=True,
    )

    chosen, (year_from, year_to), classification, focus = show_filters(all_editions)
    editions = all_editions[all_editions["bieg"].isin(chosen) & all_editions["rok"].between(year_from, year_to)]
    wins = all_wins[
        all_wins["bieg"].isin(chosen)
        & all_wins["rok"].between(year_from, year_to)
        & all_wins["klasyfikacja"].isin(CLASSIFICATION_OPTIONS[classification])
    ]
    yearly = attendance_by_year(editions)
    if yearly.empty:
        st.warning("Dla wybranych filtrów nie ma żadnej odbytej edycji. Wybierz inne biegi albo szerszy zakres lat.")
        return
    totals = totals_by_year(editions)

    focus_yearly = yearly[yearly["bieg"] == focus] if focus else yearly
    focus_wins = wins[wins["bieg"] == focus] if focus else wins
    show_kpis(focus_yearly if not focus_yearly.empty else yearly, focus_wins)

    grid = [
        ((3, 2), (lambda: show_totals(yearly, totals, focus), lambda: show_ranking(yearly, focus))),
        ((1, 1), (lambda: show_women(yearly, focus), lambda: show_countries(wins, focus))),
        ((1, 1), (lambda: show_times(wins, focus), lambda: show_pandemic(editions, focus))),
    ]
    for widths, visuals in grid:
        for column, draw in zip(st.columns(list(widths), gap="small"), visuals):
            with column, st.container(border=True):
                draw()

    show_tables(yearly, wins, editions)


main()
