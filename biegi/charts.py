"""Wykresy Plotly pokazywane w aplikacji.

Zasada: kolorem wyróżnione jest tylko to, o czym mówi wniosek nad wykresem, reszta jest szara.
"""

import numpy as np
import plotly.graph_objects as go

from biegi.analysis import BASELINE_YEAR, PERCENT, format_time

CHART_HEIGHT = 420
SMALL_CHART_HEIGHT = 340
BAR_ROW_HEIGHT = 42
RANKING_HEADROOM = 1.22
TIME_TICK_STEPS_S = (30, 60, 120, 300, 600, 900, 1800)
TIME_TICK_COUNT = 5
POLISH_SEPARATORS = ", "
PANDEMIC_YEARS = (2020, 2021)

INK = "#14213d"
MUTED = "#6b7280"
GRID = "#e5e7eb"
GREY = "#cbd2db"
NAVY = "#1e4e79"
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
        margin={"l": 8, "r": 24, "t": 16, "b": 8},
        plot_bgcolor="white",
        paper_bgcolor="white",
        font={"family": FONT, "size": 14, "color": INK},
        showlegend=show_legend,
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02, "x": 0, "title_text": None},
        hoverlabel={"bgcolor": "white", "font_size": 14},
    )
    figure.update_xaxes(showgrid=False, linecolor=GRID, tickfont={"color": MUTED}, automargin=True)
    figure.update_yaxes(gridcolor=GRID, zeroline=False, tickfont={"color": MUTED}, automargin=True)
    return figure


def mark_pandemic(figure):
    figure.add_vrect(
        x0=PANDEMIC_YEARS[0] - 0.5, x1=PANDEMIC_YEARS[1] + 0.5, fillcolor="#f3f4f6", line_width=0, layer="below"
    )
    figure.add_annotation(
        x=sum(PANDEMIC_YEARS) / 2, y=1.0, yref="paper", yanchor="bottom", text="pandemia", showarrow=False,
        font={"color": MUTED, "size": 13},
    )


def totals_chart(totals):
    """Słupki: suma uczestników w roku. Wyróżniony ostatni rok."""
    last_year = totals["rok"].max()
    colors = [ACCENT if year == last_year else NAVY for year in totals["rok"]]
    figure = go.Figure(
        go.Bar(
            x=totals["rok"],
            y=totals["uczestnicy"],
            marker_color=colors,
            hovertemplate="%{x}: %{y:,.0f} uczestników<extra></extra>",
        )
    )
    last = totals[totals["rok"] == last_year].iloc[0]
    figure.add_annotation(
        x=last_year, y=last["uczestnicy"], text=f"<b>{number(last['uczestnicy'])}</b>", showarrow=False, yshift=14,
        font={"color": ACCENT, "size": 15},
    )
    if PANDEMIC_YEARS[0] in range(totals["rok"].min(), last_year + 1):
        mark_pandemic(figure)
    figure.update_xaxes(dtick=2)
    figure.update_yaxes(tickformat=",.0f", title=None)
    return base_layout(figure)


def ranking_chart(values, label_column, value_column, value_text, highlight_top=1, height=None):
    """Poziome słupki posortowane rosnąco. Wyróżnione największe wartości, reszta szara."""
    ordered = values.sort_values(value_column)
    count = len(ordered)
    colors = [NAVY if index >= count - highlight_top else GREY for index in range(count)]
    figure = go.Figure(
        go.Bar(
            x=ordered[value_column],
            y=ordered[label_column],
            orientation="h",
            marker_color=colors,
            text=[value_text(value) for value in ordered[value_column]],
            textposition="outside",
            cliponaxis=False,
            hoverinfo="skip",
        )
    )
    base_layout(figure, height or max(SMALL_CHART_HEIGHT, BAR_ROW_HEIGHT * count))
    figure.update_xaxes(visible=False, range=[0, ordered[value_column].max() * RANKING_HEADROOM])
    figure.update_yaxes(showgrid=False, tickfont={"color": INK, "size": 14})
    return figure


def women_dumbbell_chart(shares):
    """Dla każdego biegu: udział kobiet w pierwszej edycji (szary punkt) i w ostatniej (kolorowy)."""
    figure = go.Figure()
    for row in shares.itertuples():
        figure.add_trace(
            go.Scatter(
                x=[row.udzial_na_poczatku, row.udzial_na_koncu],
                y=[row.bieg, row.bieg],
                mode="lines",
                line={"color": GREY, "width": 4},
                hoverinfo="skip",
            )
        )
    figure.add_trace(
        go.Scatter(
            x=shares["udzial_na_poczatku"],
            y=shares["bieg"],
            mode="markers",
            name="pierwsza edycja",
            marker={"color": GREY, "size": 14},
            customdata=shares["pierwszy_rok"],
            hovertemplate="%{customdata}: %{x:.1f}%<extra></extra>",
        )
    )
    figure.add_trace(
        go.Scatter(
            x=shares["udzial_na_koncu"],
            y=shares["bieg"],
            mode="markers+text",
            name="ostatnia edycja",
            marker={"color": ACCENT, "size": 16},
            text=[percent(value) for value in shares["udzial_na_koncu"]],
            textposition="middle right",
            textfont={"color": ACCENT, "size": 14},
            customdata=shares["ostatni_rok"],
            hovertemplate="%{customdata}: %{x:.1f}%<extra></extra>",
        )
    )
    figure.add_vline(x=50, line_dash="dot", line_color=MUTED)
    figure.add_annotation(x=50, y=1.04, yref="paper", text="połowa", showarrow=False, font={"color": MUTED, "size": 13})
    figure.update_xaxes(range=[0, 75], ticksuffix="%", showgrid=True, gridcolor=GRID)
    figure.update_yaxes(showgrid=False, tickfont={"color": INK, "size": 14})
    return base_layout(figure, max(SMALL_CHART_HEIGHT, BAR_ROW_HEIGHT * len(shares) + 60))


def women_share_line(totals):
    """Udział kobiet we wszystkich wybranych biegach razem, rok po roku."""
    figure = go.Figure(
        go.Scatter(
            x=totals["rok"],
            y=totals["udzial_kobiet_proc"],
            mode="lines+markers",
            line={"color": ACCENT, "width": 3},
            marker={"size": 7},
            hovertemplate="%{x}: %{y:.1f}%<extra></extra>",
            connectgaps=False,
        )
    )
    figure.update_yaxes(ticksuffix="%", rangemode="tozero")
    figure.update_xaxes(dtick=4)
    return base_layout(figure, SMALL_CHART_HEIGHT)


def times_chart(wins):
    """Czasy zwycięzców z linią trendu. Rekord trasy opisany na wykresie."""
    timed = wins.dropna(subset=["czas_s"])
    figure = go.Figure()
    for classification, rows in timed.groupby("klasyfikacja"):
        color = CLASSIFICATION_COLORS[classification]
        label = CLASSIFICATION_LABELS[classification]
        figure.add_trace(
            go.Scatter(
                x=rows["rok"],
                y=rows["czas_s"],
                mode="markers",
                name=label,
                marker={"color": color, "size": 10, "opacity": 0.75},
                customdata=np.stack([rows["czas_s"].map(format_time), rows["zawodnik"]], axis=-1),
                hovertemplate="%{x}: %{customdata[0]}, %{customdata[1]}<extra></extra>",
            )
        )
        if rows["rok"].nunique() > 1:
            slope, intercept = np.polyfit(rows["rok"].astype(float), rows["czas_s"].astype(float), 1)
            years = np.array([rows["rok"].min(), rows["rok"].max()])
            figure.add_trace(
                go.Scatter(
                    x=years, y=slope * years + intercept, mode="lines", line={"color": color, "width": 3},
                    hoverinfo="skip", showlegend=False,
                )
            )
        best = rows.loc[rows["czas_s"].idxmin()]
        figure.add_annotation(
            x=best["rok"], y=best["czas_s"], text=f"rekord {format_time(best['czas_s'])}", showarrow=True,
            arrowcolor=color, ax=0, ay=36, font={"color": color, "size": 13},
        )

    ticks = time_ticks(timed["czas_s"].min(), timed["czas_s"].max())
    figure.update_yaxes(tickvals=ticks, ticktext=[format_time(tick) for tick in ticks], autorange="reversed")
    figure.update_xaxes(dtick=2)
    return base_layout(figure, show_legend=True)


def time_ticks(fastest, slowest):
    """Okrągłe podziałki czasu (np. co 5 minut), około TIME_TICK_COUNT sztuk."""
    span = max(slowest - fastest, 1)
    step = next((step for step in TIME_TICK_STEPS_S if span / step <= TIME_TICK_COUNT), TIME_TICK_STEPS_S[-1])
    first = np.ceil(fastest / step) * step
    return np.arange(first, slowest + 1, step)


def covid_chart(latest):
    """Ostatnia edycja każdego biegu jako procent edycji z 2019 r., z linią 100%."""
    figure = ranking_chart(
        latest, "bieg", "proc_poziomu_2019", percent, highlight_top=len(latest)
    )
    figure.update_traces(
        marker_color=[NAVY if value >= PERCENT else ACCENT for value in latest.sort_values("proc_poziomu_2019")["proc_poziomu_2019"]]
    )
    figure.add_vline(x=PERCENT, line_dash="dot", line_color=MUTED)
    figure.add_annotation(
        x=PERCENT, y=1.06, yref="paper", text=f"poziom z {BASELINE_YEAR} r.", showarrow=False,
        font={"color": MUTED, "size": 13},
    )
    return figure
