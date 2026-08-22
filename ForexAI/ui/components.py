"""Skyfall AI Pro v2 - Reusable UI Components"""

import streamlit as st


def page_header(icon, title, subtitle=""):
    """Render a styled page header with icon, title and subtitle."""
    st.markdown(f"""
        <div style="display:flex;align-items:center;gap:1rem;margin-bottom:0.5rem;">
            <span style="font-size:2.5rem;">{icon}</span>
            <div>
                <h1 style="margin:0;color:#F1F5F9;font-size:2rem;font-weight:700;">{title}</h1>
                <p style="margin:0;color:#64748B;font-size:0.9rem;">{subtitle}</p>
            </div>
        </div>
    """, unsafe_allow_html=True)
    st.markdown("---")


def section_header(title, subtitle=""):
    """Render a section header with optional subtitle."""
    if subtitle:
        st.markdown(f"""
            <div style="margin-bottom:1rem;">
                <h3 style="margin:0;color:#F1F5F9;font-size:1.25rem;font-weight:600;">{title}</h3>
                <p style="margin:0;color:#64748B;font-size:0.85rem;">{subtitle}</p>
            </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
            <h3 style="margin:0 0 1rem 0;color:#F1F5F9;font-size:1.25rem;font-weight:600;">{title}</h3>
        """, unsafe_allow_html=True)


def kpi_row(metrics):
    """Render a row of KPI metric cards.

    metrics: list of dicts with keys: title, value, delta (optional), icon (optional)
    """
    cols = st.columns(len(metrics))
    for col, metric in zip(cols, metrics):
        with col:
            delta_color = "normal"
            if "delta" in metric and metric["delta"]:
                delta_str = str(metric["delta"])
                if delta_str.startswith("-") or (isinstance(metric["delta"], (int, float)) and metric["delta"] < 0):
                    delta_color = "inverse"
            st.metric(
                label=metric["title"],
                value=metric["value"],
                delta=metric.get("delta", None),
                delta_color=delta_color
            )


def info_card(title, content, icon="ℹ️"):
    """Render an info card with title, content and icon."""
    st.markdown(f"""
        <div style="background-color:#1E293B;border:1px solid #1E3A5F;border-radius:0.75rem;padding:1.25rem;margin-bottom:1rem;">
            <div style="display:flex;align-items:center;gap:0.5rem;margin-bottom:0.5rem;">
                <span style="font-size:1.2rem;">{icon}</span>
                <span style="color:#F1F5F9;font-weight:600;font-size:1rem;">{title}</span>
            </div>
            <div style="color:#94A3B8;font-size:0.9rem;line-height:1.5;">{content}</div>
        </div>
    """, unsafe_allow_html=True)


def status_badge(status, text):
    """Render a colored status badge."""
    colors = {
        "online": ("#22C55E", "rgba(34,197,94,0.15)"),
        "offline": ("#EF4444", "rgba(239,68,68,0.15)"),
        "warning": ("#F59E0B", "rgba(245,158,11,0.15)"),
        "info": ("#38BDF8", "rgba(56,189,248,0.15)"),
    }
    fg, bg = colors.get(status, colors["info"])
    st.markdown(f"""
        <span style="display:inline-flex;align-items:center;gap:0.4rem;
            background-color:{bg};color:{fg};padding:0.25rem 0.75rem;
            border-radius:9999px;font-size:0.75rem;font-weight:600;">
            <span style="width:6px;height:6px;border-radius:50%;background-color:{fg};"></span>
            {text}
        </span>
    """, unsafe_allow_html=True)


def trade_card(ticket, symbol, type_, volume, profit, open_price, current_price):
    """Render a trade card for open positions."""
    profit_color = "#22C55E" if profit >= 0 else "#EF4444"
    type_color = "#22C55E" if type_ == "BUY" else "#EF4444"
    st.markdown(f"""
        <div style="background-color:#1E293B;border:1px solid #1E3A5F;border-radius:0.75rem;padding:1rem;margin-bottom:0.75rem;">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.5rem;">
                <div style="display:flex;align-items:center;gap:0.5rem;">
                    <span style="color:{type_color};font-weight:700;font-size:0.85rem;">{type_}</span>
                    <span style="color:#F1F5F9;font-weight:600;">{symbol}</span>
                    <span style="color:#64748B;font-size:0.8rem;">#{ticket}</span>
                </div>
                <span style="color:{profit_color};font-weight:700;font-size:1.1rem;">${profit:+.2f}</span>
            </div>
            <div style="display:flex;justify-content:space-between;color:#64748B;font-size:0.8rem;">
                <span>Vol: {volume:.2f}</span>
                <span>Open: {open_price:.5f}</span>
                <span>Current: {current_price:.5f}</span>
            </div>
        </div>
    """, unsafe_allow_html=True)
