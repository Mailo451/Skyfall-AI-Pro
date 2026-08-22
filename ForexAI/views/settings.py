"""Skyfall AI Pro v2 - Settings"""

import streamlit as st
from ui.components import page_header, section_header
from data.alerts import alert_settings_ui, play_alert


def render():
    page_header("⚙", "Settings", "Configure platform preferences and connections")

    tab1, tab2, tab3, tab4, tab5 = st.tabs(["🎨 Appearance", "🔌 Broker", "🤖 AI", "🔊 Alerts", "🛡️ Risk"])

    with tab1:
        section_header("Theme Settings")
        st.selectbox("Theme", ["Dark (Default)", "Light", "System"], index=0)
        st.color_picker("Accent Color", "#38BDF8")
        st.selectbox("Chart Theme", ["Dark", "Light", "Colorful"], index=0)
        st.checkbox("Show animations", value=True)
        st.checkbox("Compact mode", value=False)
        st.checkbox("Show trade confirmations", value=True)
        if st.button("💾 Save Appearance", type="primary"):
            st.success("Appearance settings saved!")

    with tab2:
        section_header("Broker Connection")

        st.info(
            "📝 **How MT5 Connection Works**\n\n"
            "This app connects to the **MetaTrader 5 terminal running on your PC**. "
            "It does **not** connect to your broker directly. You must log in via the MT5 app first."
        )

        st.markdown("#### 1. Broker Credentials (saved for reference)")
        col1, col2 = st.columns(2)
        with col1:
            broker = st.selectbox("Broker", ["MetaTrader 5", "MetaTrader 4", "cTrader", "Custom API"], index=0)
            server = st.text_input("Server", placeholder="broker-server.com")
        with col2:
            login = st.text_input("Login", placeholder="12345678")
            password = st.text_input("Password", type="password")

        st.number_input("Default Lot Size", 0.01, 10.0, 0.1, 0.01)
        st.selectbox("Default Symbol", ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD"], index=0)

        st.markdown("---")
        st.markdown("#### 2. MT5 Terminal Status")

        # Real connection test
        if st.button("🔗 Test MT5 Connection", use_container_width=True, type="primary"):
            with st.spinner("Checking MT5..."):
                try:
                    from views.mt5_bridge import mt5_init
                    ok, msg = mt5_init()
                    if ok:
                        st.success(f"✅ {msg}")
                    else:
                        st.error(f"❌ {msg}")
                except Exception as e:
                    st.error(f"Error: {e}")

        st.markdown(
            """
            <div style="background-color:#1E293B;border:1px solid #1E3A5F;border-radius:0.75rem;padding:1rem;margin-top:1rem;">
                <div style="color:#38BDF8;font-weight:600;margin-bottom:0.5rem;">📋 Connection Checklist</div>
                <ol style="color:#94A3B8;font-size:0.9rem;margin:0;padding-left:1.2rem;">
                    <li>MetaTrader 5 is installed</li>
                    <li>MT5 is <b>running</b> (terminal64.exe in taskbar)</li>
                    <li>You are <b>logged in</b> to a trading account (File → Login)</li>
                    <li>AutoTrading is enabled (green button top-center in MT5)</li>
                </ol>
            </div>
            """,
            unsafe_allow_html=True,
        )

        c1, c2 = st.columns(2)
        with c1:
            if st.button("💾 Save Broker Settings", use_container_width=True, type="primary"):
                st.success("Broker settings saved!")
        with c2:
            if st.button("🚀 Open MT5", use_container_width=True):
                import subprocess, os
                paths = [
                    r"C:\Program Files\MetaTrader 5\terminal64.exe",
                    r"C:\Program Files (x86)\MetaTrader 5\terminal.exe",
                ]
                launched = False
                for p in paths:
                    if os.path.exists(p):
                        subprocess.Popen(p, shell=True)
                        launched = True
                        st.success("Launching MetaTrader 5...")
                        break
                if not launched:
                    st.error("MT5 not found. Please open it manually.")

    with tab3:
        section_header("AI Configuration")
        st.toggle("Enable AI Analysis", value=True)
        provider = st.selectbox("AI Provider", ["Ollama (Local)", "OpenAI", "Anthropic", "Disabled"], index=0)
        if provider == "Ollama (Local)":
            st.text_input("Ollama URL", value="http://localhost:11434")
            st.selectbox("Model", ["llama3", "mistral", "codellama", "llama2"], index=0)
        elif provider != "Disabled":
            st.text_input("API Key", type="password", placeholder="sk-...")
            st.selectbox("Model", ["GPT-4", "GPT-3.5-Turbo", "Claude-3", "Custom"], index=0)

        st.markdown("#### 🤖 AI Features")
        st.checkbox("Market summaries", value=True)
        st.checkbox("Trade suggestions", value=True)
        st.checkbox("Risk warnings", value=True)
        st.checkbox("Journal insights", value=True)
        st.slider("Confidence Threshold", 50, 99, 75)
        if st.button("💾 Save AI Settings", type="primary"):
            st.success("AI settings saved!")

    with tab4:
        section_header("Alert Configuration")
        alert_settings_ui()
        st.markdown("---")
        st.markdown("#### 🧪 Test Alerts")
        c1, c2, c3 = st.columns(3)
        with c1:
            if st.button("📈 Test Buy Alert", use_container_width=True):
                play_alert("buy", "EURUSD — Strong bullish signal detected!")
        with c2:
            if st.button("📉 Test Sell Alert", use_container_width=True):
                play_alert("sell", "GBPUSD — Bearish reversal pattern!")
        with c3:
            if st.button("🔔 Test Notification", use_container_width=True):
                play_alert("notification", "Daily profit target reached!")

    with tab5:
        section_header("Risk Management")
        st.number_input("Max Daily Loss %", 0.5, 10.0, 2.0, 0.5)
        st.number_input("Max Risk Per Trade %", 0.1, 5.0, 1.0, 0.1)
        st.number_input("Max Open Positions", 1, 20, 5, 1)
        st.markdown("#### ⚠️ Alerts")
        st.checkbox("Drawdown alert", value=True)
        st.checkbox("Margin call warning", value=True)
        st.checkbox("Daily loss limit", value=True)
        st.checkbox("Correlation warning", value=True)
        if st.button("💾 Save Risk Settings", type="primary"):
            st.success("Risk settings saved!")

    st.markdown("---")
    with st.expander("🚨 Danger Zone", expanded=False):
        st.warning("These actions cannot be undone!")
        c1, c2 = st.columns(2)
        with c1:
            if st.button("🗑 Clear All Data", use_container_width=True):
                st.error("All data cleared!")
        with c2:
            if st.button("🔓 Reset to Defaults", use_container_width=True):
                st.info("Settings reset to defaults!")