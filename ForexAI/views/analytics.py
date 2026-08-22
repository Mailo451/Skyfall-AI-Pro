"""Skyfall AI Pro v2 - Analytics"""

import streamlit as st
from ui.components import page_header, section_header
from ui.charts import win_rate_gauge, profit_distribution_chart, monthly_returns_chart, drawdown_chart, equity_curve_chart
from data.market_data import get_performance_stats, get_trade_history, get_equity_curve


def render():
    page_header("📈", "Analytics", "Deep-dive performance metrics and trade analysis")

    stats = get_performance_stats()
    trades = get_trade_history(days=30)
    equity = get_equity_curve(days=30)

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("Total Trades", stats['total_trades'])
    c2.metric("Winning", stats['winning_trades'], f"{stats['win_rate']:.1f}%")
    c3.metric("Losing", stats['losing_trades'])
    c4.metric("Profit Factor", f"{stats['profit_factor']:.2f}")
    c5.metric("Best Trade", f"${stats['best_trade']:,.2f}")
    c6.metric("Worst Trade", f"${stats['worst_trade']:,.2f}")

    st.markdown("---")

    col1, col2 = st.columns([1, 2])
    with col1:
        st.subheader("🎯 Win Rate")
        fig_gauge = win_rate_gauge(stats["win_rate"])
        st.plotly_chart(fig_gauge, use_container_width=True, config={"displayModeBar": False})
    with col2:
        st.subheader("📈 Equity & Balance")
        fig_equity = equity_curve_chart(equity, height=300)
        st.plotly_chart(fig_equity, use_container_width=True, config={"displayModeBar": False})

    st.markdown("---")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("📊 Profit Distribution")
        fig_dist = profit_distribution_chart(trades, height=300)
        st.plotly_chart(fig_dist, use_container_width=True, config={"displayModeBar": False})
    with col2:
        st.subheader("📅 Monthly Returns")
        fig_monthly = monthly_returns_chart(trades, height=300)
        st.plotly_chart(fig_monthly, use_container_width=True, config={"displayModeBar": False})

    st.markdown("---")
    st.subheader("📉 Drawdown Analysis")
    fig_dd = drawdown_chart(equity, height=250)
    st.plotly_chart(fig_dd, use_container_width=True, config={"displayModeBar": False})

    st.markdown("---")
    st.subheader("📜 Trade History")
    styled = trades.copy()
    styled["open_time"] = styled["open_time"].dt.strftime("%Y-%m-%d %H:%M")
    styled["close_time"] = styled["close_time"].dt.strftime("%Y-%m-%d %H:%M")
    st.dataframe(styled, use_container_width=True, hide_index=True)
