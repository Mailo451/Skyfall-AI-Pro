"""Skyfall AI Pro v2 - Live Trading (Mobile-Optimized)"""

import streamlit as st
from ui.components import page_header, section_header, info_card
from ui.charts import candlestick_with_volume
from data.live_data import get_live_ohlc, symbol_to_yahoo
from views.mt5_bridge import get_price, send_order


def render():
    page_header("🤖", "Live Trading", "Execute trades with real-time market data")

    # Symbol & timeframe
    c1, c2 = st.columns(2)
    with c1:
        symbol = st.selectbox("Symbol", ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD", "AUDUSD"], index=0)
    with c2:
        tf = st.selectbox("Timeframe", ["M1", "M5", "M15", "H1", "H4"], index=2)

    # Chart
    section_header("📈 Price Chart")
    try:
        ohlc = get_live_ohlc(symbol_to_yahoo(symbol), period="2d", interval="15m")
        fig = candlestick_with_volume(ohlc, symbol=symbol, height=420)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    except Exception as e:
        st.error(f"Chart error: {e}")

    st.markdown("---")

    # Order Entry — vertical stack on mobile, compact on desktop
    section_header("⚡ Quick Order")

    with st.form(key="order_form", clear_on_submit=False):
        o1, o2 = st.columns(2)
        with o1:
            lot_size = st.number_input("Lot Size", 0.01, 10.0, 0.1, 0.01)
        with o2:
            sl_pips = st.number_input("SL (pips)", 10, 500, 50, 10)

        st.slider("Risk Preview %", 0.1, 5.0, 1.0, 0.1, help="Simulated risk based on lot size")

        # Large touch-friendly buttons
        b1, b2 = st.columns(2)
        with b1:
            buy_btn = st.form_submit_button("📈 BUY", use_container_width=True, type="primary")
        with b2:
            sell_btn = st.form_submit_button("📉 SELL", use_container_width=True)

    if buy_btn:
        with st.spinner("Executing BUY..."):
            res = send_order(symbol, "BUY", lot_size, sl=sl_pips)
            st.success(res["msg"]) if res["ok"] else st.error(res["err"])

    if sell_btn:
        with st.spinner("Executing SELL..."):
            res = send_order(symbol, "SELL", lot_size, sl=sl_pips)
            st.success(res["msg"]) if res["ok"] else st.error(res["err"])

    # Price ticker
    st.markdown("---")
    p1, p2, p3 = st.columns(3)
    price_data = get_price(symbol)
    if price_data:
        with p1:
            st.metric("Bid", f"{price_data['bid']:.5f}")
        with p2:
            st.metric("Ask", f"{price_data['ask']:.5f}")
        with p3:
            spread = (price_data['ask'] - price_data['bid']) * 10000
            st.metric("Spread", f"{spread:.1f} pips")
    else:
        st.info("Price data unavailable")