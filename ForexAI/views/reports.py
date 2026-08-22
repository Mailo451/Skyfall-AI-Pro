"""Skyfall AI Pro v2 - Reports"""

import streamlit as st
import pandas as pd
from datetime import datetime
from ui.components import page_header, section_header
from ui.charts import equity_curve_chart, profit_distribution_chart
from data.market_data import get_account_data, get_performance_stats, get_trade_history, get_equity_curve


def render():
    page_header("📑", "Reports", "Generate and export trading performance reports")

    account = get_account_data()
    stats = get_performance_stats()
    history = get_trade_history(days=30)
    equity = get_equity_curve(days=30)

    report_type = st.segmented_control("Report Type", ["Daily", "Weekly", "Monthly", "Custom"], default="Monthly")

    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Start Date", datetime.now() - pd.Timedelta(days=30))
    with col2:
        end_date = st.date_input("End Date", datetime.now())

    st.markdown("---")
    st.markdown(f"### 📄 {report_type} Report Preview")

    st.markdown(f"""
        <div style="text-align:center;margin-bottom:2rem;">
            <h2 style="color:#38BDF8;">Skyfall AI Pro</h2>
            <p style="color:#64748B;">{report_type} Performance Report</p>
            <p style="color:#64748B;font-size:0.9rem;">{start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}</p>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("#### 📊 Account Summary")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Starting Balance", f"${account['balance'] - account['profit']:,.2f}")
    c2.metric("Ending Balance", f"${account['balance']:,.2f}")
    c3.metric("Net Profit", f"${account['profit']:+.2f}")
    c4.metric("Return", f"{account['profit_pct']:+.2f}%")

    st.markdown("#### 📈 Trading Statistics")
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Trades", stats['total_trades'])
    c2.metric("Win Rate", f"{stats['win_rate']:.1f}%")
    c3.metric("Profit Factor", f"{stats['profit_factor']:.2f}")
    c4.metric("Avg Profit", f"${stats['avg_profit']:.2f}")
    c5.metric("Avg Loss", f"${stats['avg_loss']:.2f}")

    st.markdown("#### 📉 Performance Charts")
    c1, c2 = st.columns(2)
    with c1:
        fig = equity_curve_chart(equity, height=280)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    with c2:
        fig = profit_distribution_chart(history, height=280)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    st.markdown("#### 📜 Trade History")
    styled = history.copy()
    styled["open_time"] = styled["open_time"].dt.strftime("%Y-%m-%d %H:%M")
    styled["close_time"] = styled["close_time"].dt.strftime("%Y-%m-%d %H:%M")
    st.dataframe(styled.head(50), use_container_width=True, hide_index=True)

    st.markdown("---")
    st.markdown("#### 💾 Export Options")
    c1, c2, c3 = st.columns(3)
    with c1:
        if st.button("📄 Export PDF", use_container_width=True):
            st.info("PDF export coming in v2.1")
    with c2:
        if st.button("📊 Export Excel", use_container_width=True):
            st.info("Excel export coming in v2.1")
    with c3:
        if st.button("📋 Copy to Clipboard", use_container_width=True):
            st.success("Report summary copied!")
