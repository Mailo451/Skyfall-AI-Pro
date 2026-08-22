"""Skyfall AI Pro v2 - Portfolio (MT5 via local bridge)"""

import streamlit as st
import plotly.graph_objects as go
from ui.components import page_header, section_header, info_card
from data.market_data import get_trade_history


def render():
    page_header("💼", "Portfolio", "Manage your open positions and exposure")

    # ── MT5 via local bridge ─────────────────────────────────
    mt5_ok = False
    try:
        from views import mt5_bridge
        ok, msg = mt5_bridge.mt5_status()
        mt5_ok = ok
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
        st.warning(f"🟡 MT5 Bridge Error: {e}")
        from data.market_data import get_account_data, get_open_positions
        account = get_account_data()
        positions = get_open_positions()

    history = get_trade_history(days=30)

    # ── Account Metrics ──────────────────────────────────────
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Balance", f"${account['balance']:,.2f}")
    c2.metric("Equity", f"${account['equity']:,.2f}")
    c3.metric("Margin Used", f"${account['margin']:,.2f}")
    c4.metric("Free Margin", f"${account['free_margin']:,.2f}")
    c5.metric("Margin Level", f"{account['margin_level']:.1f}%")

    st.markdown("---")

    # ── Open Positions ───────────────────────────────────────
    section_header("📂 Open Positions", f"{len(positions)} active trades")

    if len(positions) > 0:
        for idx, row in positions.iterrows():
            profit_color = "#22C55E" if row['profit'] >= 0 else "#EF4444"
            col1, col2, col3, col4, col5, col6 = st.columns([1.5, 1, 1, 1.5, 1.5, 1])
            with col1:
                st.markdown(f"<span style='color:#F1F5F9;font-weight:700;'>{row['symbol']}</span> <span style='color:{profit_color};font-size:0.8rem;'>{row['type']}</span>", unsafe_allow_html=True)
            with col2:
                st.markdown(f"<span style='color:#94A3B8;font-size:0.85rem;'>Vol: {row['volume']:.2f}</span>", unsafe_allow_html=True)
            with col3:
                st.markdown(f"<span style='color:#94A3B8;font-size:0.85rem;'>@{row['open_price']:.5f}</span>", unsafe_allow_html=True)
            with col4:
                st.markdown(f"<span style='color:#F1F5F9;font-weight:600;'>${row['profit']:+.2f}</span>", unsafe_allow_html=True)
            with col5:
                st.markdown(f"<span style='color:#64748B;font-size:0.8rem;'>Swap: ${row['swap']:.2f}</span>", unsafe_allow_html=True)
            with col6:
                if st.button("❌ Close", key=f"close_{row['ticket']}", use_container_width=True):
                    if mt5_ok:
                        try:
                            from views import mt5_bridge
                            res = mt5_bridge.close_pos(row['ticket'])
                            if res["ok"]:
                                st.success(f"✅ {res['msg']}")
                                st.rerun()
                            else:
                                st.error(f"❌ {res['err']}")
                        except Exception as e:
                            st.error(f"❌ Close failed: {e}")
                    else:
                        st.success(f"✅ SIMULATED: Position #{row['ticket']} closed")

        st.markdown("---")

        # ── Exposure Charts ──────────────────────────────────
        col1, col2 = st.columns(2)
        with col1:
            section_header("📊 Exposure by Volume")
            fig = go.Figure(go.Pie(
                labels=positions["symbol"], values=positions["volume"], hole=0.55,
                marker_colors=["#38BDF8","#22C55E","#F59E0B","#EF4444","#8B5CF6"],
                textinfo="label+percent", textfont=dict(color="#F1F5F9"),
            ))
            fig.update_layout(paper_bgcolor="#0B0F19", plot_bgcolor="#0B0F19",
                font=dict(color="#94A3B8"), height=300, showlegend=False,
                margin=dict(l=20,r=20,t=40,b=20),
                annotations=[dict(text="Volume",x=0.5,y=0.5,font_size=16,showarrow=False,font_color="#F1F5F9")])
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

        with col2:
            section_header("💰 Exposure by P/L")
            abs_profit = positions["profit"].abs()
            colors = ["#22C55E" if p >= 0 else "#EF4444" for p in positions["profit"]]
            fig2 = go.Figure(go.Pie(
                labels=positions["symbol"], values=abs_profit, hole=0.55,
                marker_colors=colors, textinfo="label+percent", textfont=dict(color="#F1F5F9"),
            ))
            fig2.update_layout(paper_bgcolor="#0B0F19", plot_bgcolor="#0B0F19",
                font=dict(color="#94A3B8"), height=300, showlegend=False,
                margin=dict(l=20,r=20,t=40,b=20),
                annotations=[dict(text="P/L",x=0.5,y=0.5,font_size=16,showarrow=False,font_color="#F1F5F9")])
            st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})
    else:
        info_card("No Open Positions", "Your portfolio is empty. Go to Live Trading to open positions.", icon="📭")

    st.markdown("---")

    # ── Recent Closed Trades ─────────────────────────────────
    section_header("📜 Recent Closed Trades")
    recent = history.head(10).copy()
    recent["open_time"] = recent["open_time"].dt.strftime("%Y-%m-%d %H:%M")
    recent["close_time"] = recent["close_time"].dt.strftime("%Y-%m-%d %H:%M")
    st.dataframe(
        recent[["ticket","symbol","type","volume","profit","open_time","close_time","duration"]],
        use_container_width=True, hide_index=True,
        column_config={
            "ticket": st.column_config.NumberColumn("Ticket", width="small"),
            "symbol": st.column_config.TextColumn("Symbol", width="small"),
            "type": st.column_config.TextColumn("Type", width="small"),
            "volume": st.column_config.NumberColumn("Vol", format="%.2f", width="small"),
            "profit": st.column_config.NumberColumn("P/L", format="$%.2f", width="small"),
            "open_time": st.column_config.TextColumn("Open", width="medium"),
            "close_time": st.column_config.TextColumn("Close", width="medium"),
            "duration": st.column_config.TextColumn("Duration", width="small"),
        },
    )
