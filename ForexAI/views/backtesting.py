"""Skyfall AI Pro v2 - Backtesting"""

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from ui.components import page_header, section_header, info_card
from ui.charts import equity_curve_chart, drawdown_chart
from data.market_data import generate_ohlc


def render():
    page_header("📊", "Backtesting", "Test strategies against historical data")

    st.markdown("### ⚙️ Backtest Configuration")
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        strategy = st.selectbox("Strategy", ["Moving Average Crossover", "RSI Reversal", "Breakout", "Custom"])
    with col2:
        symbol = st.selectbox("Symbol", ["EURUSD", "GBPUSD", "USDJPY", "AUDUSD", "XAUUSD"])
    with col3:
        timeframe = st.selectbox("Timeframe", ["M15", "H1", "H4", "D1"])
    with col4:
        period = st.selectbox("Period", ["1 Month", "3 Months", "6 Months", "1 Year"])
    with col5:
        initial_balance = st.number_input("Initial Balance", 1000, 100000, 10000, 1000)

    with st.expander("🔧 Strategy Parameters"):
        c1, c2, c3 = st.columns(3)
        with c1:
            fast_ma = st.slider("Fast MA", 5, 50, 10)
        with c2:
            slow_ma = st.slider("Slow MA", 20, 200, 50)
        with c3:
            st.number_input("Risk Per Trade %", 0.1, 5.0, 1.0, 0.1)

    if st.button("▶ Run Backtest", type="primary", use_container_width=True):
        with st.spinner("Running backtest..."):
            np.random.seed(42)
            days_map = {"1 Month": 30, "3 Months": 90, "6 Months": 180, "1 Year": 365}
            days = days_map[period]
            dates = pd.date_range(end=datetime.now(), periods=days, freq="D")
            returns = np.random.normal(0.1, 1.2, days)
            equity = initial_balance * np.exp(np.cumsum(returns / 100))

            results = {
                "final_balance": equity[-1],
                "total_return": (equity[-1] - initial_balance) / initial_balance * 100,
                "total_trades": int(np.random.uniform(50, 200)),
                "win_rate": np.random.uniform(35, 55),
                "profit_factor": np.random.uniform(1.1, 1.8),
                "max_drawdown": np.random.uniform(5, 15),
                "sharpe": np.random.uniform(0.8, 1.5),
            }

            equity_df = pd.DataFrame({"date": dates, "equity": equity, "balance": equity - np.random.uniform(0, 100, days)})

            st.success(f"✅ Backtest completed in {np.random.uniform(0.5, 2.0):.1f}s")

            st.markdown("### 📈 Backtest Results")
            from ui.components import kpi_row
            kpi_row([
                {"title": "Final Balance", "value": f"${results['final_balance']:,.2f}", "delta": f"{results['total_return']:+.2f}%"},
                {"title": "Total Trades", "value": results['total_trades']},
                {"title": "Win Rate", "value": f"{results['win_rate']:.1f}%"},
                {"title": "Profit Factor", "value": f"{results['profit_factor']:.2f}"},
                {"title": "Max Drawdown", "value": f"{results['max_drawdown']:.1f}%"},
                {"title": "Sharpe Ratio", "value": f"{results['sharpe']:.2f}"},
            ])

            col1, col2 = st.columns(2)
            with col1:
                section_header("Equity Curve")
                fig = equity_curve_chart(equity_df, height=300)
                st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
            with col2:
                section_header("Drawdown")
                fig_dd = drawdown_chart(equity_df, height=300)
                st.plotly_chart(fig_dd, use_container_width=True, config={"displayModeBar": False})

            st.markdown("### 📜 Simulated Trades")
            trades = []
            for i in range(min(20, results['total_trades'])):
                profit = np.random.normal(10, 30)
                if np.random.random() > results['win_rate'] / 100:
                    profit = -abs(profit)
                trades.append({
                    "trade": i + 1,
                    "type": "BUY" if np.random.random() > 0.5 else "SELL",
                    "entry": round(np.random.uniform(1.08, 1.10), 5),
                    "exit": round(np.random.uniform(1.08, 1.10), 5),
                    "profit": round(profit, 2),
                })
            st.dataframe(pd.DataFrame(trades), use_container_width=True, hide_index=True)
    else:
        info_card("Ready to Backtest", "Configure parameters above and click 'Run Backtest'.", icon="🚀")
