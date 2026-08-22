"""Skyfall AI Pro v2 - Plotly Chart Components"""

import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np

# ── Color Palette ───────────────────────────────────────────
PRIMARY = "#38BDF8"
SUCCESS = "#22C55E"
DANGER = "#EF4444"
WARNING = "#F59E0B"
BG_DARK = "#0B0F19"
BG_CARD = "#1E293B"
TEXT_PRIMARY = "#F1F5F9"
TEXT_SECONDARY = "#94A3B8"
BORDER = "#1E3A5F"


def _base_layout(fig, height=400, show_legend=True, title=None):
    fig.update_layout(
        paper_bgcolor=BG_DARK,
        plot_bgcolor=BG_CARD,
        font=dict(color=TEXT_SECONDARY, size=12),
        height=height,
        showlegend=show_legend,
        margin=dict(l=40, r=40, t=60 if title else 40, b=40),
        title=dict(text=title, font=dict(color=TEXT_PRIMARY, size=16)) if title else None,
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=TEXT_SECONDARY)),
    )
    fig.update_xaxes(gridcolor=BORDER, zerolinecolor=BORDER)
    fig.update_yaxes(gridcolor=BORDER, zerolinecolor=BORDER)
    return fig


def candlestick_chart(ohlc, symbol="EURUSD", height=450):
    fig = go.Figure()
    fig.add_trace(go.Candlestick(
        x=ohlc["timestamp"], open=ohlc["open"], high=ohlc["high"],
        low=ohlc["low"], close=ohlc["close"],
        increasing_line_color=SUCCESS, decreasing_line_color=DANGER,
        name="Price"
    ))
    return _base_layout(fig, height=height, show_legend=False, title=f"{symbol} Price Action")


def candlestick_with_volume(ohlc, symbol="EURUSD", height=500):
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True,
                        vertical_spacing=0.03, row_heights=[0.75, 0.25])
    fig.add_trace(go.Candlestick(
        x=ohlc["timestamp"], open=ohlc["open"], high=ohlc["high"],
        low=ohlc["low"], close=ohlc["close"],
        increasing_line_color=SUCCESS, decreasing_line_color=DANGER,
    ), row=1, col=1)
    colors = [SUCCESS if row["close"] >= row["open"] else DANGER for _, row in ohlc.iterrows()]
    fig.add_trace(go.Bar(x=ohlc["timestamp"], y=ohlc["volume"], marker_color=colors, opacity=0.5), row=2, col=1)
    fig.update_xaxes(rangeslider_visible=False)
    return _base_layout(fig, height=height, show_legend=False, title=f"{symbol} with Volume")


def equity_curve_chart(equity_df, height=350):
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=equity_df["date"], y=equity_df["equity"],
        mode="lines", line=dict(color=PRIMARY, width=2.5), fill="tozeroy",
        fillcolor="rgba(56,189,248,0.1)", name="Equity"
    ))
    fig.add_trace(go.Scatter(
        x=equity_df["date"], y=equity_df["balance"],
        mode="lines", line=dict(color=SUCCESS, width=1.5, dash="dot"), name="Balance"
    ))
    return _base_layout(fig, height=height, show_legend=True, title="Equity Curve")


def drawdown_chart(equity_df, height=250):
    rolling_max = equity_df["equity"].cummax()
    drawdown = (equity_df["equity"] - rolling_max) / rolling_max * 100
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=equity_df["date"], y=drawdown,
        mode="lines", line=dict(color=DANGER, width=2), fill="tozeroy",
        fillcolor="rgba(239,68,68,0.1)", name="Drawdown"
    ))
    return _base_layout(fig, height=height, show_legend=False, title="Drawdown Analysis")


def profit_distribution_chart(trades_df, height=300):
    profits = trades_df["profit"].values
    fig = go.Figure()
    fig.add_trace(go.Histogram(
        x=profits, nbinsx=20,
        marker_color=[SUCCESS if p >= 0 else DANGER for p in profits],
        opacity=0.8
    ))
    fig.add_vline(x=0, line_dash="dash", line_color=TEXT_SECONDARY)
    return _base_layout(fig, height=height, show_legend=False, title="P/L Distribution")


def monthly_returns_chart(trades_df, height=300):
    trades_df = trades_df.copy()
    trades_df["month"] = trades_df["close_time"].dt.to_period("M")
    monthly = trades_df.groupby("month")["profit"].sum().reset_index()
    monthly["month_str"] = monthly["month"].astype(str)
    colors = [SUCCESS if p >= 0 else DANGER for p in monthly["profit"]]
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=monthly["month_str"], y=monthly["profit"],
        marker_color=colors, opacity=0.85
    ))
    return _base_layout(fig, height=height, show_legend=False, title="Monthly Returns")


def win_rate_gauge(win_rate, height=280):
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=win_rate,
        number={"suffix": "%", "font": {"size": 36, "color": TEXT_PRIMARY}},
        delta={"reference": 50, "valueformat": ".1f"},
        gauge={
            "axis": {"range": [0, 100], "tickcolor": TEXT_SECONDARY},
            "bar": {"color": PRIMARY},
            "bgcolor": BG_CARD,
            "bordercolor": BORDER,
            "steps": [
                {"range": [0, 40], "color": "rgba(239,68,68,0.2)"},
                {"range": [40, 60], "color": "rgba(245,158,11,0.2)"},
                {"range": [60, 100], "color": "rgba(34,197,94,0.2)"},
            ],
            "threshold": {
                "line": {"color": SUCCESS, "width": 3},
                "thickness": 0.8, "value": 50
            }
        }
    ))
    return _base_layout(fig, height=height, show_legend=False, title="Win Rate")


def exposure_pie(positions_df, height=300):
    fig = go.Figure(go.Pie(
        labels=positions_df["symbol"],
        values=positions_df["volume"],
        hole=0.55,
        marker_colors=[PRIMARY, SUCCESS, WARNING, DANGER, "#8B5CF6"],
        textinfo="label+percent",
        textfont=dict(color=TEXT_PRIMARY),
    ))
    fig.update_layout(
        paper_bgcolor=BG_DARK, plot_bgcolor=BG_DARK,
        font=dict(color=TEXT_SECONDARY),
        height=height, showlegend=False,
        margin=dict(l=20, r=20, t=40, b=20),
        annotations=[dict(text="Exposure", x=0.5, y=0.5, font_size=16, showarrow=False, font_color=TEXT_PRIMARY)]
    )
    return fig
