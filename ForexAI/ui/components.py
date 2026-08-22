"""Reusable native Streamlit components for the Skyfall workspace."""

import streamlit as st


def page_header(icon, title, subtitle=""):
    st.title(f"{icon} {title}")
    if subtitle:
        st.caption(subtitle)


def section_header(title, subtitle=""):
    st.subheader(title)
    if subtitle:
        st.caption(subtitle)


def kpi_row(metrics):
    columns = st.columns(len(metrics), vertical_alignment="center")
    for column, metric in zip(columns, metrics):
        with column:
            delta = metric.get("delta")
            delta_color = "inverse" if str(delta).startswith("-") else "normal"
            st.metric(metric["title"], metric["value"], delta=delta, delta_color=delta_color)


def info_card(title, content, icon=":material/info:"):
    with st.container(border=True):
        st.markdown(f"{icon} **{title}**")
        st.caption(content)


def status_badge(status, text):
    colors = {"online": "green", "offline": "red", "warning": "orange", "info": "blue"}
    icons = {"online": ":material/check_circle:", "offline": ":material/error:", "warning": ":material/warning:", "info": ":material/info:"}
    st.badge(text, icon=icons.get(status, icons["info"]), color=colors.get(status, "blue"))


def trade_card(ticket, symbol, type_, volume, profit, open_price, current_price):
    with st.container(border=True):
        left, right = st.columns([3, 1], vertical_alignment="center")
        with left:
            color = "green" if type_ == "BUY" else "red"
            st.markdown(f":{color}[**{type_}**]  **{symbol}**  `#{ticket}`")
            st.caption(f"Volume {volume:.2f} · Open {open_price:.5f} · Current {current_price:.5f}")
        with right:
            st.metric("P&L", f"${profit:+.2f}", delta_color="normal" if profit >= 0 else "inverse")
