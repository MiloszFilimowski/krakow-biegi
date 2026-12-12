"""Wykresy Plotly pokazywane w aplikacji.

Zasada: kolorem wyróżniony jest wybrany bieg (albo, bez wyboru, to, o czym mówi podpis wykresu), reszta jest szara.
"""

import numpy as np
import plotly.graph_objects as go

from biegi.analysis import BASELINE_YEAR, PERCENT, format_time

CHART_HEIGHT = 300
BAR_ROW_HEIGHT = 34
RANKING_HEADROOM = 1.25
TIME_TICK_COUNT = 5
TIME_TICK_STEPS_S = (30, 60, 120, 300, 600, 900, 1800)
POLISH_SEPARATORS = ", "
PANDEMIC_YEARS = (2020, 2021)

INK = "#14213d"
MUTED = "#6b7280"
GRID = "#eceef1"
GREY = "#cbd2db"
NAVY = "#1e4e79"
LIGHT_NAVY = "#8aa4bd"
ACCENT = "#c2410c"
CLASSIFICATION_COLORS = {"M": NAVY, "K": ACCENT}
CLASSIFICATION_LABELS = {"K": "kobiety", "M": "mężczyźni"}
FONT = "Arial, Helvetica, sans-serif"  # czcionka systemowa: Plotly mierzy podpisy, zanim wczyta się czcionka strony


def number(value):
    return f"{value:,.0f}".replace(",", " ")


def percent(value):
    return f"{value:.0f}%"


def base_layout(figure, height=CHART_HEIGHT, show_legend=False):
    figure.update_layout(
        height=height,
        separators=POLISH_SEPARATORS,
        margin={"l": 4, "r": 16, "t": 24, "b": 4},
        plot_bgcolor="white",
        paper_bgcolor="white",
        font={"family": FONT, "size": 12, "color": INK},
        showlegend=show_legend,
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.0, "x": 0, "title_text": None},
        hoverlabel={"bgcolor": "white", "font_size": 13},
        dragmode=False,
    )
    figure.update_xaxes(showgrid=False, linecolor=GRID, tickfont={"color": MUTED}, automargin=True, fixedrange=True)
    figure.update_yaxes(gridcolor=GRID, zeroline=False, tickfont={"color": MUTED}, automargin=True, fixedrange=True)
    return figure


def keep_colors_on_select(figure):
    """Plotly przyciemnia niezaznaczone słupki; kolory ustawiamy sami, więc to wyłączamy."""
    figure.update_traces(selected={"marker": {"opacity": 1}}, unselected={"marker": {"opacity": 1}})
    return figure


def mark_pandemic(figure):
    figure.add_vrect(
        x0=PANDEMIC_YEARS[0] - 0.5, x1=PANDEMIC_YEARS[1] + 0.5, fillcolor="#f3f4f6", line_width=0, layer="below"
    )
    figure.add_annotation(
        x=sum(PANDEMIC_YEARS) / 2, y=1.0, yref="paper", yanchor="bottom", text="pandemia", showarrow=False,
        font={"color": MUTED, "size": 11},
    )


def totals_chart(totals, focus=None):
    """Suma uczestników w roku. Z wybranym biegiem: suma szara, wybrany bieg kolorowy na jej tle."""
    figure = go.Figure()
    last_year = totals["rok"].max()
    if focus is None:
        colors = [ACCENT if year == last_year else NAVY for year in totals["rok"]]
        figure.add_trace(
            go.Bar(x=totals["rok"], y=totals["uczestnicy"], marker_color=colors, name="wszystkie biegi",
                   hovertemplate="%{x}: %{y:,.0f}<extra></extra>")
        )
    else:
        name, rows = focus
        figure.add_trace(
            go.Bar(x=totals["rok"], y=totals["uczestnicy"], marker_color=GREY, name="wszystkie wybrane biegi",
                   hovertemplate="%{x}: %{y:,.0f}<extra>razem</extra>")
        )
        figure.add_trace(
            go.Bar(x=rows["rok"], y=rows["uczestnicy"], marker_color=ACCENT, name=name,
                   hovertemplate="%{x}: %{y:,.0f}<extra>" + name + "</extra>")
        )
        figure.update_layout(barmode="overlay")
    if PANDEMIC_YEARS[0] in range(int(totals["rok"].min()), int(last_year) + 1):
        mark_pandemic(figure)
    figure.update_xaxes(dtick=4)
    figure.update_yaxes(tickformat=",.0f")
    return base_layout(figure, show_legend=focus is not None)


def ranking_chart(values, label_column, value_column, value_text, highlight=(), height=None):
    """Poziome słupki posortowane rosnąco. Wyróżnione podane etykiety, reszta szara."""
    ordered = values.sort_values(value_column)
    colors = [NAVY if label in highlight else GREY for label in ordered[label_column]]
    figure = go.Figure(
        go.Bar(
            x=ordered[value_column],
            y=ordered[label_column],
            orientation="h",
            marker_color=colors,
            text=[value_text(value) for value in ordered[value_column]],
            textposition="outside",
            cliponaxis=False,
            hovertemplate="%{y}: %{text}<extra></extra>",
        )
    )
    base_layout(figure, height or max(CHART_HEIGHT, BAR_ROW_HEIGHT * len(ordered)))
    figure.update_xaxes(visible=False, range=[0, ordered[value_column].max() * RANKING_HEADROOM])
    figure.update_yaxes(showgrid=False, tickfont={"color": INK, "size": 12})
    return keep_colors_on_select(figure)


def women_dumbbell_chart(shares, focus=None):
    """Udział kobiet w pierwszej (szary punkt) i ostatniej edycji (kolor) każdego biegu."""
    figure = go.Figure()
    for row in shares.itertuples():
        figure.add_trace(
            go.Scatter(x=[row.udzial_na_poczatku, row.udzial_na_koncu], y=[row.bieg, row.bieg], mode="lines",
                       line={"color": GREY, "width": 3}, hoverinfo="skip")
        )
    figure.add_trace(
        go.Scatter(
            x=shares["udzial_na_poczatku"], y=shares["bieg"], mode="markers", marker={"color": GREY, "size": 11},
            customdata=shares["pierwszy_rok"], hovertemplate="%{customdata}: %{x:.1f}%<extra></extra>",
        )
    )
    last_colors = [ACCENT if focus in (None, race) else LIGHT_NAVY for race in shares["bieg"]]
    figure.add_trace(
        go.Scatter(
            x=shares["udzial_na_koncu"], y=shares["bieg"], mode="markers+text",
            marker={"color": last_colors, "size": 13},
            text=[percent(value) for value in shares["udzial_na_koncu"]], textposition="middle right",
            textfont={"color": last_colors, "size": 12},
            customdata=shares["ostatni_rok"], hovertemplate="%{customdata}: %{x:.1f}%<extra></extra>",
        )
    )
    figure.add_vline(x=50, line_dash="dot", line_color=MUTED)
    figure.update_xaxes(range=[0, 78], ticksuffix="%", showgrid=True, gridcolor=GRID)
    figure.update_yaxes(showgrid=False, tickfont={"color": INK, "size": 12})
    return base_layout(figure, max(CHART_HEIGHT, BAR_ROW_HEIGHT * len(shares) + 40))


def times_chart(wins):
    """Czasy zwycięzców z linią trendu. Oś odwrócona: wyżej znaczy szybciej."""
    timed = wins.dropna(subset=["czas_s"])
    figure = go.Figure()
    for classification, rows in timed.groupby("klasyfikacja"):
        color = CLASSIFICATION_COLORS[classification]
        figure.add_trace(
            go.Scatter(
                x=rows["rok"], y=rows["czas_s"], mode="markers", name=CLASSIFICATION_LABELS[classification],
                marker={"color": color, "size": 8, "opacity": 0.75},
                customdata=np.stack([rows["czas_s"].map(format_time), rows["zawodnik"]], axis=-1),
                hovertemplate="%{x}: %{customdata[0]}, %{customdata[1]}<extra></extra>",
            )
        )
        if rows["rok"].nunique() > 1:
            slope, intercept = np.polyfit(rows["rok"].astype(float), rows["czas_s"].astype(float), 1)
            years = np.array([rows["rok"].min(), rows["rok"].max()])
            figure.add_trace(
                go.Scatter(x=years, y=slope * years + intercept, mode="lines", line={"color": color, "width": 2.5},
                           hoverinfo="skip", showlegend=False)
            )
    ticks = time_ticks(timed["czas_s"].min(), timed["czas_s"].max())
    figure.update_yaxes(tickvals=ticks, ticktext=[format_time(tick) for tick in ticks], autorange="reversed")
    figure.update_xaxes(dtick=4)
    return base_layout(figure, show_legend=True)


def time_ticks(fastest, slowest):
    """Okrągłe podziałki czasu (np. co 5 minut), około TIME_TICK_COUNT sztuk."""
    span = max(slowest - fastest, 1)
    step = next((step for step in TIME_TICK_STEPS_S if span / step <= TIME_TICK_COUNT), TIME_TICK_STEPS_S[-1])
    first = np.ceil(fastest / step) * step
    return np.arange(first, slowest + 1, step)


def covid_chart(latest, focus=None):
    """Ostatnia edycja każdego biegu jako procent edycji z 2019 r., z linią 100%."""
    highlight = [focus] if focus else list(latest["bieg"])
    figure = ranking_chart(latest, "bieg", "proc_poziomu_2019", percent, highlight=highlight)
    figure.add_vline(x=PERCENT, line_dash="dot", line_color=MUTED)
    figure.add_annotation(
        x=PERCENT, y=1.0, yref="paper", yanchor="bottom", text=f"poziom {BASELINE_YEAR}", showarrow=False,
        font={"color": MUTED, "size": 11},
    )
    return figure
