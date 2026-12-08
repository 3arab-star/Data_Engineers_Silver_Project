import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import streamlit as st


NAVY = "#102A43"
SECONDARY = "#173F65"
ACCENT = "#2878E5"
CYAN = "#4B9BFA"
POSITIVE = "#16A36A"
NEGATIVE = "#E05252"
GRID = "#EDF2F7"
BLUE_COLORS = [
    "#8FC5FF", "#6EAFFF", "#4B9BFA", "#2878E5",
    "#236BC4", "#1D5FBF", "#173F65", "#102A43",
]
BLUE_SCALE = [
    [0.0, "#DDEBFA"],
    [0.25, "#9CC8F5"],
    [0.5, "#4B9BFA"],
    [0.75, "#2878E5"],
    [1.0, "#102A43"],
]


def show_chart(fig, **kwargs):
    kwargs.setdefault("width", "stretch")
    return st.plotly_chart(fig, **kwargs)


def layout(fig, height=420, title=None):
    fig.update_layout(
        template="plotly_white",
        height=height,
        title=dict(text=title, font=dict(size=16, color=NAVY)) if title else None,
        font=dict(family="Segoe UI, Arial, sans-serif", color=NAVY),
        colorway=BLUE_COLORS,
        coloraxis_colorscale=BLUE_SCALE,
        paper_bgcolor="white",
        plot_bgcolor="white",
        margin=dict(l=42, r=24, t=54 if title else 24, b=42),
        legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0),
        hoverlabel=dict(bgcolor="#FFFFFF", bordercolor=GRID, font=dict(color=NAVY)),
    )
    fig.update_xaxes(showgrid=True, gridcolor=GRID, zeroline=False)
    fig.update_yaxes(showgrid=True, gridcolor=GRID, zeroline=False)
    return fig


def line_chart(df, x, y, color=None, title=None):
    fig = px.line(df, x=x, y=y, color=color, markers=True,
                  color_discrete_sequence=BLUE_COLORS)
    for index, trace in enumerate(fig.data):
        trace.update(
            line=dict(color=BLUE_COLORS[index % len(BLUE_COLORS)], width=3),
            marker=dict(size=6, color=BLUE_COLORS[index % len(BLUE_COLORS)]),
        )
    if color is None and len(fig.data) == 1:
        fig.update_traces(fill="tozeroy", fillcolor="rgba(75, 155, 250, 0.12)")
    return layout(fig, title=title)


def bar_chart(df, x, y, color=None, title=None, horizontal=False):
    if horizontal:
        fig = px.bar(df, x=y, y=x, orientation="h", color=color,
                     color_discrete_sequence=BLUE_COLORS,
                     color_continuous_scale=BLUE_SCALE)
    else:
        fig = px.bar(df, x=x, y=y, color=color,
                     color_discrete_sequence=BLUE_COLORS,
                     color_continuous_scale=BLUE_SCALE)
    if color is None and len(fig.data) == 1:
        count = len(fig.data[0].x if horizontal else fig.data[0].y)
        colors = [BLUE_COLORS[round(i * (len(BLUE_COLORS) - 1) / max(count - 1, 1))]
                  for i in range(count)]
        fig.update_traces(marker=dict(color=colors, line=dict(color="#FFFFFF", width=1)))
    return layout(fig, title=title)


def histogram(series, title, x_title):
    values = pd.to_numeric(pd.Series(series), errors="coerce").dropna()
    counts, edges = np.histogram(values, bins=30)
    centers = (edges[:-1] + edges[1:]) / 2
    widths = np.diff(edges)
    colors = [BLUE_COLORS[round(i * (len(BLUE_COLORS) - 1) / max(len(centers) - 1, 1))]
              for i in range(len(centers))]
    fig = go.Figure(go.Bar(
        x=centers,
        y=counts,
        width=widths,
        marker=dict(color=colors, line=dict(color="#FFFFFF", width=1)),
        hovertemplate=f"{x_title}: %{{x:,.2f}}<br>Frequency: %{{y}}<extra></extra>",
    ))
    fig.update_layout(
        bargap=0.04,
        xaxis_title=x_title,
        yaxis_title="Frequency",
        yaxis=dict(rangemode="tozero"),
    )
    return layout(fig, height=420, title=title)


def box_chart(df, y, x=None, title=None):
    fig = px.box(df, x=x, y=y, color=x, color_discrete_sequence=BLUE_COLORS)
    fig.update_traces(line=dict(color=SECONDARY), marker=dict(color=ACCENT, size=4))
    return layout(fig, title=title)


def scatter(df, x, y, color=None, size=None, title=None):
    fig = px.scatter(df, x=x, y=y, color=color or y, size=size,
                     opacity=0.8, color_discrete_sequence=BLUE_COLORS,
                     color_continuous_scale=BLUE_SCALE)
    fig.update_traces(marker=dict(line=dict(color="#FFFFFF", width=1)))
    return layout(fig, title=title)
