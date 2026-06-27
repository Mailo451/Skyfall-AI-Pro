from PIL import Image
import streamlit as st

# ======================================
# PAGE CONFIG
# ======================================

logo = Image.open("assets/logo.png")

st.set_page_config(
    page_title="Skyfall AI Pro",
    page_icon=logo,
    layout="wide",
    initial_sidebar_state="expanded"
)

# ======================================
# SIDEBAR
# ======================================

st.sidebar.image(logo, width=180)

st.sidebar.markdown(
    """
    <h2 style='text-align:center;color:#38BDF8;'>
    Skyfall AI Pro
    </h2>
    """,
    unsafe_allow_html=True
)

st.sidebar.caption("Professional Algorithmic Trading Platform")

st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigation",
    [
        "🏠 Dashboard",
        "📊 Backtesting",
        "🤖 Live Trading",
        "🧠 AI Analysis",
        "📑 Reports",
        "⚙ Settings"
    ]
)

st.sidebar.markdown("---")

st.sidebar.success("🟢 MT5 Status: Connected")
st.sidebar.info("EUR/USD • M15")

# ======================================
# DASHBOARD
# ======================================

if page == "🏠 Dashboard":

    left_logo, right_title = st.columns([1,5])

    with left_logo:
        st.image(logo, width=130)

    with right_title:
        st.title("Skyfall AI Pro")
        st.caption("Professional Algorithmic Trading Platform")

    st.markdown("---")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "💰 Balance",
        "$10,000",
        "+0.00%"
    )

    col2.metric(
        "📈 Win Rate",
        "34.1%",
        "+1.2%"
    )

    col3.metric(
        "🔥 Profit Factor",
        "1.42",
        "+0.08"
    )

    col4.metric(
        "📊 Trades",
        "478",
        "+5"
    )

    st.markdown("---")

    left, right = st.columns([2,1])

    with left:

        st.subheader("📈 Equity Curve")

        st.info("Interactive chart coming soon.")

        st.subheader("💹 Live EUR/USD Chart")

        st.info("Candlestick chart coming soon.")

    with right:

        st.subheader("⚡ Quick Actions")

        if st.button("▶ Run Backtest"):
            st.success("Backtest Started!")

        if st.button("🤖 Connect MT5"):
            st.success("Connected Successfully!")

        if st.button("📑 Generate Report"):
            st.success("Report Generated!")

        st.markdown("---")

        st.subheader("🤖 AI Status")

        st.metric(
            "Confidence",
            "91%"
        )

        st.success("Trend: Bullish")

        st.info("Signal: BUY")

    st.markdown("---")

    st.subheader("📜 System Logs")

    st.code("""
[INFO] Skyfall AI Pro Started

[INFO] Connected to MetaTrader 5

[INFO] EUR/USD Loaded

[INFO] Indicators Loaded

[INFO] AI Engine Ready

[INFO] Waiting for Signals...
""")

# ======================================
# BACKTESTING
# ======================================

elif page == "📊 Backtesting":

    st.title("📊 Backtesting")

    st.write("Run historical simulations here.")

# ======================================
# LIVE TRADING
# ======================================

elif page == "🤖 Live Trading":

    st.title("🤖 Live Trading")

    st.write("Start and stop live trading here.")

# ======================================
# AI ANALYSIS
# ======================================

elif page == "🧠 AI Analysis":

    st.title("🧠 AI Analysis")

    st.write("AI predictions and confidence will appear here.")

# ======================================
# REPORTS
# ======================================

elif page == "📑 Reports":

    st.title("📑 Reports")

    st.write("Performance reports and statistics.")

# ======================================
# SETTINGS
# ======================================

elif page == "⚙ Settings":

    st.title("⚙ Settings")

    st.write("Configure trading settings here.")