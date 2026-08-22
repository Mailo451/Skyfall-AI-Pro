"""Skyfall AI Pro v2 - AI Analysis Center (Ollama-powered)"""

import streamlit as st
from ui.components import page_header, section_header, info_card
from ui.charts import candlestick_with_volume
from data.market_data import get_ai_signals
from data.live_data import get_live_ohlc, symbol_to_yahoo
from data.ai_client import analyze_market, explain_chart_pattern, ollama_chat
from data.alerts import play_alert


def render():
    page_header("🧠", "AI Analysis Center", "AI-powered market insights via Ollama")

    # ── Model Status ─────────────────────────────────────────
    col1, col2, col3 = st.columns(3)
    with col1:
        st.info("🦙 Ollama Mode")
    with col2:
        if st.button("🔄 Test Connection", use_container_width=True):
            with st.spinner("Checking Ollama..."):
                test = ollama_chat("Say 'Ollama is ready' and nothing else.")
                if "ready" in test.lower():
                    st.success("✅ Ollama connected!")
                else:
                    st.error(test)
    with col3:
        model = st.selectbox("Model", ["llama3", "mistral", "codellama", "llama2"], index=0)

    st.markdown("---")

    # ── Symbol Selection for Analysis ────────────────────────
    col1, col2 = st.columns(2)
    with col1:
        analyze_symbol = st.selectbox("Analyze Symbol", ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD", "AUDUSD"])
    with col2:
        analyze_tf = st.selectbox("Timeframe", ["M15", "H1", "H4", "D1"])

    if st.button("🧠 Run AI Analysis", type="primary", use_container_width=True):
        with st.spinner(f"Analyzing {analyze_symbol} with Ollama... This may take 10-30 seconds"):
            try:
                # Get live data
                ohlc = get_live_ohlc(symbol_to_yahoo(analyze_symbol), period="2d", interval="15m")
                latest = ohlc.iloc[-1]
                prev = ohlc.iloc[-5] if len(ohlc) > 5 else ohlc.iloc[0]

                price_data = {
                    "close": round(latest["close"], 5),
                    "high": round(latest["high"], 5),
                    "low": round(latest["low"], 5),
                    "volume_trend": "Increasing" if latest["volume"] > prev["volume"] else "Decreasing"
                }

                # Call Ollama
                analysis = analyze_market(analyze_symbol, price_data, analyze_tf, model)

                # Parse the response
                st.session_state.ai_analysis = analysis
                st.session_state.ai_symbol = analyze_symbol
                st.success("✅ Analysis complete!")

                # Parse signal for alert
                lines = analysis.split("\n")
                parsed = {}
                for line in lines:
                    if ":" in line:
                        key, val = line.split(":", 1)
                        parsed[key.strip().upper()] = val.strip()

                # Trigger alert based on signal
                signal = parsed.get("SIGNAL", "WAIT")
                if signal == "BUY":
                    play_alert("buy", f"{analyze_symbol} — AI recommends BUY at {price_data['close']}")
                elif signal == "SELL":
                    play_alert("sell", f"{analyze_symbol} — AI recommends SELL at {price_data['close']}")

            except Exception as e:
                st.error(f"Analysis failed: {e}")

    # ── Display Analysis Results ─────────────────────────────
    if "ai_analysis" in st.session_state:
        analysis = st.session_state.ai_analysis

        # Parse key values from the text response
        lines = analysis.split("\n")
        parsed = {}
        for line in lines:
            if ":" in line:
                key, val = line.split(":", 1)
                parsed[key.strip().upper()] = val.strip()

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            confidence = parsed.get("CONFIDENCE", "N/A")
            st.metric("Confidence", f"{confidence}%")
        with col2:
            signal = parsed.get("SIGNAL", "WAIT")
            signal_color = "normal" if signal == "BUY" else "inverse" if signal == "SELL" else "off"
            st.metric("Signal", signal, delta_color=signal_color)
        with col3:
            st.metric("Trend", parsed.get("TREND", "Neutral"))
        with col4:
            st.metric("Risk", parsed.get("RISK", "Medium"))

        st.markdown("---")

        # Reasoning
        reasoning = parsed.get("REASONING", analysis)
        info_card("📝 AI Analysis", reasoning, icon="🤖")

        # Key Levels
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Support Levels**")
            support = parsed.get("SUPPORT", "1.0800, 1.0750, 1.0700")
            for level in support.split(","):
                st.markdown(f"- <span style='color:#22C55E;font-family:monospace;'>{level.strip()}</span>", unsafe_allow_html=True)
        with col2:
            st.markdown("**Resistance Levels**")
            resistance = parsed.get("RESISTANCE", "1.0900, 1.0950, 1.1000")
            for level in resistance.split(","):
                st.markdown(f"- <span style='color:#EF4444;font-family:monospace;'>{level.strip()}</span>", unsafe_allow_html=True)

        # Raw output expander
        with st.expander("🔍 Raw AI Output"):
            st.code(analysis)

    st.markdown("---")

    # ── Chart with AI Overlay ────────────────────────────────
    section_header("📈 AI-Annotated Chart")
    try:
        display_symbol = st.session_state.get("ai_symbol", "EURUSD")
        ohlc = get_live_ohlc(symbol_to_yahoo(display_symbol), period="2d", interval="15m")
        fig = candlestick_with_volume(ohlc, symbol=display_symbol, height=500)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    except Exception as e:
        st.error(f"Chart unavailable: {e}")

    st.markdown("---")

    # ── Chart Explanation ────────────────────────────────────
    section_header("📖 Chart Explanation", "AI-generated description of price action")

    if st.button("🗣 Explain This Chart", use_container_width=True):
        with st.spinner("Ollama is analyzing the chart..."):
            try:
                ohlc = get_live_ohlc(symbol_to_yahoo("EURUSD"), period="2d", interval="15m")
                summary = f"""
                Symbol: EURUSD
                Latest close: {ohlc['close'].iloc[-1]:.5f}
                Latest high: {ohlc['high'].iloc[-1]:.5f}
                Latest low: {ohlc['low'].iloc[-1]:.5f}
                20-period trend: {'Up' if ohlc['close'].iloc[-1] > ohlc['close'].iloc[-20] else 'Down'}
                Volume: {ohlc['volume'].iloc[-1]:,.0f}
                """
                explanation = explain_chart_pattern(summary, model)
                info_card("Chart Explanation", explanation, icon="📖")
            except Exception as e:
                st.error(f"Explanation failed: {e}")

    st.markdown("---")

    # ── AI Capabilities ────────────────────────────────────
    section_header("🔮 AI Capabilities")
    features = [
        ("📊 Market Summary", "AI-generated daily market overview via Ollama"),
        ("💡 Trade Ideas", "Real-time trade suggestions based on local AI analysis"),
        ("📖 Chart Explanation", "Natural language description of price action"),
        ("⚠ Risk Analysis", "Position risk assessment using local LLM"),
        ("📓 Journal Insights", "Pattern detection from your trading history"),
        ("🔧 Strategy Suggestions", "AI-recommended strategy optimizations"),
    ]
    cols = st.columns(3)
    for idx, (icon_title, desc) in enumerate(features):
        with cols[idx % 3]:
            st.markdown(f"""
                <div style="background-color:#1E293B;border:1px solid #1E3A5F;border-radius:0.75rem;padding:1rem;margin-bottom:1rem;height:120px;">
                    <div style="color:#38BDF8;font-weight:600;margin-bottom:0.5rem;">{icon_title}</div>
                    <div style="color:#94A3B8;font-size:0.85rem;">{desc}</div>
                </div>
            """, unsafe_allow_html=True)
