"""Skyfall AI Pro v2 - Dashboard (MT5 via local bridge)"""

import streamlit as st
from ui.components import page_header, section_header, kpi_row, info_card
from ui.charts import candlestick_with_volume, equity_curve_chart
from data.market_data import get_market_watch, get_ai_signals
from data.live_data import get_live_ohlc, symbol_to_yahoo


def render():
    page_header("🏠", "Dashboard", "Real-time overview of your trading performance")

    # ── MT5 Connection via local bridge ─────────────────────
    try:
        from views import mt5_bridge
        ok, msg = mt5_bridge.mt5_status()
        if ok:
            st.success(f"🟢 MT5 Live — {msg}")
            account = mt5_bridge.get_account()
            positions = mt5_bridge.get_positions()
        else:
            st.warning(f"🟡 MT5 Offline — {msg}")
            from data.market_data import get_account_data, get_open_positions
            account = get_account_data()
            positions = get_open_positions()
    except Exception as e:
        st.error(f"🔴 MT5 Error: {e}")
        from data.market_data import get_account_data, get_open_positions
        account = get_account_data()
        positions = get_open_positions()

    ai = get_ai_signals()

    # ── KPI Row ──────────────────────────────────────────────
    kpi_row([
        {"title": "Balance", "value": f"${account['balance']:,.2f}", "delta": f"${account['profit']:+.2f}", "icon": "💰"},
        {"title": "Equity", "value": f"${account['equity']:,.2f}", "delta": f"{account['profit_pct']:+.2f}%", "icon": "📈"},
        {"title": "Free Margin", "value": f"${account['free_margin']:,.2f}", "icon": "💵"},
        {"title": "Margin Level", "value": f"{account['margin_level']:.1f}%", "icon": "📊"},
        {"title": "Open Positions", "value": len(positions), "icon": "📂"},
        {"title": "AI Confidence", "value": f"{ai['overall_confidence']}%", "delta": ai['signal'], "icon": "🤖"},
    ])

    st.markdown("---")

    # ── Main Content ─────────────────────────────────────────
    col_main, col_side = st.columns([3, 1])

    with col_main:
        section_header("📈 Live Chart", "EUR/USD M15")
        try:
            try:
                from views import mt5_bridge
                ohlc = mt5_bridge.get_ohlc("EURUSD", "M15", 200)
            except:
                ohlc = get_live_ohlc(symbol_to_yahoo("EURUSD"), period="2d", interval="15m")
            fig = candlestick_with_volume(ohlc, symbol="EURUSD", height=420)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        except Exception as e:
            st.error(f"Chart error: {e}")

        section_header("📈 Equity Curve")
        from data.market_data import get_equity_curve
        equity = get_equity_curve(days=30)
        fig_eq = equity_curve_chart(equity, height=280)
        st.plotly_chart(fig_eq, use_container_width=True, config={"displayModeBar": False})

    with col_side:
        section_header("🤖 AI Status")
        info_card("Signal", f"<b style='color:#38BDF8'>{ai['signal']}</b> — {ai['trend']}", icon="🎯")
        info_card("Analysis", ai['analysis'][:200] + "...", icon="📝")
        if st.button("🔄 Refresh", use_container_width=True):
            st.rerun()

        st.markdown("---")
        section_header("📡 Market Watch")
        watch = get_market_watch()
        for _, row in watch.head(6).iterrows():
            color = "#22C55E" if row['change'] >= 0 else "#EF4444"
            arrow = "▲" if row['change'] >= 0 else "▼"
            st.markdown(f"""
                <div style="display:flex;justify-content:space-between;padding:0.5rem 0;border-bottom:1px solid #1E3A5F;">
                    <span style="color:#F1F5F9;font-weight:600;">{row['symbol']}</span>
                    <div style="text-align:right;">
                        <div style="color:#F1F5F9;font-weight:600;">{row['bid']:.5f}</div>
                        <div style="color:{color};font-size:0.75rem;">{arrow} {abs(row['change']):.2f}%</div>
                    </div>
                </div>
            """, unsafe_allow_html=True)

    st.markdown("---")

    # ── Bottom Row ───────────────────────────────────────────
    col1, col2 = st.columns([2, 1])
    with col1:
        section_header("📂 Open Positions")
        if len(positions) > 0:
            st.dataframe(
                positions[["ticket","symbol","type","volume","open_price","current_price","profit","swap"]],
                use_container_width=True, hide_index=True,
                column_config={
                    "ticket": st.column_config.NumberColumn("Ticket", width="small"),
                    "symbol": st.column_config.TextColumn("Symbol", width="small"),
                    "type": st.column_config.TextColumn("Type", width="small"),
                    "volume": st.column_config.NumberColumn("Vol", format="%.2f", width="small"),
                    "open_price": st.column_config.NumberColumn("Open", format="%.5f", width="small"),
                    "current_price": st.column_config.NumberColumn("Current", format="%.5f", width="small"),
                    "profit": st.column_config.NumberColumn("P/L", format="$%.2f", width="small"),
                    "swap": st.column_config.NumberColumn("Swap", format="$%.2f", width="small"),
                },
            )
        else:
            info_card("No Open Positions", "Your portfolio is flat. Go to Live Trading to open positions.", icon="📭")

    with col2:
        section_header("📜 System Logs")
        logs = [
            ("🟢", "MT5 Connected", "Just now"),
            ("🤖", f"AI Signal: {ai['signal']}", "2 min ago"),
            ("📊", "EURUSD position opened", "15 min ago"),
            ("✅", "Daily profit target reached", "1h ago"),
        ]
        for icon, msg, time in logs:
            st.markdown(f"""
                <div style="display:flex;align-items:center;gap:0.5rem;padding:0.4rem 0;border-bottom:1px solid #1E3A5F;">
                    <span style="font-size:1rem;">{icon}</span>
                    <div style="flex:1;">
                        <div style="color:#F1F5F9;font-size:0.85rem;">{msg}</div>
                        <div style="color:#64748B;font-size:0.7rem;">{time}</div>
                    </div>
                </div>
            """, unsafe_allow_html=True)
