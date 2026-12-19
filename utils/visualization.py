"""Plotly charts for cluster testing."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def _style(fig: go.Figure, title: str) -> go.Figure:
    fig.update_layout(
        title=title,
        template="plotly_white",
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(color="#1A2332", family="Segoe UI, sans-serif"),
        title_font=dict(size=16, color="#0B1F3A"),
        margin=dict(l=40, r=20, t=60, b=40),
        legend_title_text="Cluster",
    )
    return fig


def cluster_size_bar(series: pd.Series, names: dict[int, str], colors: dict[int, str], title: str) -> go.Figure:
    counts = series.value_counts().sort_index()
    labels = [f"{idx}: {names.get(int(idx), idx)}" for idx in counts.index]
    bar_colors = [colors.get(int(idx), "#2F5D8C") for idx in counts.index]
    fig = go.Figure(
        go.Bar(x=labels, y=counts.values, marker_color=bar_colors, text=counts.values, textposition="outside")
    )
    fig.update_yaxes(title="Records")
    fig.update_xaxes(title="")
    return _style(fig, title)


def pca_scatter(
    labeled: pd.DataFrame,
    cluster_col: str,
    names: dict[int, str],
    colors: dict[int, str],
    title: str,
    highlight: pd.Series | None = None,
) -> go.Figure:
    plot_df = labeled.copy()
    plot_df["Segment"] = plot_df[cluster_col].map(lambda c: f"{int(c)} · {names.get(int(c), c)}")
    color_map = {f"{idx} · {names.get(int(idx), idx)}": colors.get(int(idx), "#2F5D8C") for idx in names}
    fig = px.scatter(
        plot_df,
        x="PC1",
        y="PC2",
        color="Segment",
        color_discrete_map=color_map,
        opacity=0.72,
        hover_data=[c for c in ["CustomerID", "Facility_ID", "Month"] if c in plot_df.columns],
    )
    if highlight is not None:
        fig.add_trace(
            go.Scatter(
                x=[float(highlight["PC1"])],
                y=[float(highlight["PC2"])],
                mode="markers",
                marker=dict(size=16, color="#111111", symbol="star", line=dict(width=1, color="white")),
                name="Tested record",
            )
        )
    return _style(fig, title)


def comparison_bar(comparison: pd.DataFrame, title: str) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Bar(name="This record", x=comparison["Feature"], y=comparison["This record"], marker_color="#1D4E89"))
    fig.add_trace(go.Bar(name="Cluster average", x=comparison["Feature"], y=comparison["Cluster average"], marker_color="#0F766E"))
    fig.update_layout(barmode="group")
    fig.update_xaxes(tickangle=-25)
    return _style(fig, title)
