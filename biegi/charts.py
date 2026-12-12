"""Wykresy Plotly pokazywane w aplikacji."""

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from biegi.analysis import BASELINE_YEAR, format_time

CHART_HEIGHT = 440
TIME_TICK_COUNT = 6
POLISH_SEPARATORS = ", "
CLASSIFICATION_LABELS = {"K": "kobiety", "M": "mężczyźni"}
CLASSIFICATION_COLORS = {"kobiety": "#c2410c", "mężczyźni": "#1d4ed8"}


def with_gap_years(yearly):
    """Dodaje puste wiersze dla lat bez biegu, żeby linia na wykresie była w tych latach przerwana."""
    parts = []
    for race, rows in yearly.groupby("bieg"):
        all_years = range(int(rows["rok"].min()), int(rows["rok"].max()) + 1)
        parts.append(rows.set_index("rok").reindex(all_years).assign(bieg=race).rename_axis("rok").reset_index())
    return pd.concat(parts, ignore_index=True)


def finish(figure, y_title, legend_title="Bieg"):
    figure.update_layout(
        height=CHART_HEIGHT,
        separators=POLISH_SEPARATORS,
        margin={"l": 10, "r": 10, "t": 30, "b": 10},
        legend_title_text=legend_title,
        hovermode="x unified",
        yaxis_title=y_title,
        xaxis_title="Rok",
    )
    figure.update_xaxes(dtick=2)
    return figure


def finish_counts(figure, legend_title="Bieg"):
    figure.update_traces(hovertemplate="%{y:,.0f}")
    figure.update_yaxes(tickformat=",.0f")
    return finish(figure, "Liczba uczestników", legend_title)


def attendance_chart(yearly):
    figure = px.line(with_gap_years(yearly), x="rok", y="uczestnicy", color="bieg", markers=True)
    return finish_counts(figure)


def yearly_change_chart(yearly):
    changes = yearly.dropna(subset=["zmiana_proc"])
    figure = px.bar(changes, x="rok", y="zmiana_proc", color="bieg", barmode="group")
    figure.update_traces(hovertemplate="%{y:+.1f}%")
    return finish(figure, "Zmiana do poprzedniej edycji (%)")


def women_share_chart(yearly):
    mixed = yearly[yearly["mezczyzni"] > 0]
    figure = px.line(with_gap_years(mixed), x="rok", y="udzial_kobiet_proc", color="bieg", markers=True)
    figure.update_traces(hovertemplate="%{y:.1f}%")
    return finish(figure, "Udział kobiet (%)")


def gender_chart(yearly):
    totals = yearly.groupby("rok", as_index=False)[["kobiety", "mezczyzni"]].sum()
    totals = totals.rename(columns={"mezczyzni": "mężczyźni"})
    long = totals.melt(id_vars="rok", var_name="grupa", value_name="uczestnicy")
    figure = px.bar(long, x="rok", y="uczestnicy", color="grupa", color_discrete_map=CLASSIFICATION_COLORS)
    return finish_counts(figure, legend_title="Grupa")


def countries_chart(countries):
    ordered = countries.sort_values("zwyciestwa")
    figure = px.bar(ordered, x="zwyciestwa", y="kraj", color="kontynent", orientation="h", text="zwyciestwa")
    figure.update_traces(textposition="outside", cliponaxis=False)
    figure.update_layout(
        height=max(CHART_HEIGHT, 26 * len(ordered)),
        margin={"l": 10, "r": 10, "t": 30, "b": 10},
        legend_title_text="Kontynent",
        xaxis_title="Liczba zwycięstw",
        yaxis_title=None,
        yaxis={"categoryorder": "total ascending"},
    )
    return figure


def times_chart(wins):
    timed = wins.dropna(subset=["czas_s"]).copy()
    timed["grupa"] = timed["klasyfikacja"].map(CLASSIFICATION_LABELS)
    timed["czas"] = timed["czas_s"].map(format_time)

    figure = go.Figure()
    for group, rows in timed.groupby("grupa"):
        color = CLASSIFICATION_COLORS[group]
        figure.add_trace(
            go.Scatter(
                x=rows["rok"],
                y=rows["czas_s"],
                mode="markers",
                name=group,
                marker={"color": color, "size": 9},
                customdata=rows[["czas", "zawodnik"]],
                hovertemplate="%{customdata[0]} – %{customdata[1]}<extra>" + group + "</extra>",
            )
        )
        if rows["rok"].nunique() > 1:
            slope, intercept = np.polyfit(rows["rok"].astype(float), rows["czas_s"].astype(float), 1)
            years = np.array([rows["rok"].min(), rows["rok"].max()])
            figure.add_trace(
                go.Scatter(
                    x=years,
                    y=slope * years + intercept,
                    mode="lines",
                    name=f"trend – {group}",
                    line={"color": color, "dash": "dash"},
                    hoverinfo="skip",
                )
            )

    ticks = np.linspace(timed["czas_s"].min(), timed["czas_s"].max(), TIME_TICK_COUNT)
    figure.update_yaxes(tickvals=ticks, ticktext=[format_time(tick) for tick in ticks])
    figure.update_layout(
        height=CHART_HEIGHT,
        margin={"l": 10, "r": 10, "t": 30, "b": 10},
        legend_title_text=None,
        yaxis_title="Czas zwycięzcy",
        xaxis_title="Rok",
    )
    figure.update_xaxes(dtick=2)
    return figure


def covid_chart(recovery):
    figure = px.bar(recovery, x="rok", y="proc_poziomu_2019", color="bieg", barmode="group")
    figure.update_traces(hovertemplate="%{y:.0f}%")
    figure.add_hline(y=100, line_dash="dash", line_color="#6b7280", annotation_text=f"poziom z {BASELINE_YEAR} r.", annotation_position="top left")
    figure = finish(figure, f"Frekwencja jako % poziomu z {BASELINE_YEAR} r.")
    figure.update_xaxes(dtick=1)
    return figure


def shares_chart(shares):
    figure = px.bar(shares, x="rok", y="uczestnicy", color="bieg")
    return finish_counts(figure)
