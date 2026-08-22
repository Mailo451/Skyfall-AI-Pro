import sys, os
project_root = os.path.dirname(os.path.abspath(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

import hmac

import streamlit as st
from dotenv import load_dotenv
from PIL import Image
from streamlit_autorefresh import st_autorefresh

# ======================================
# AUTH CONFIG
# ======================================
# Load local credentials before reading the authentication settings. The .env
# file remains local and is never rendered in the UI.
load_dotenv(os.path.join(project_root, ".env"), override=False)
DEFAULT_USER = os.getenv("SKYFALL_USER", "admin")
DEFAULT_PASS = os.getenv("SKYFALL_PASS", "skyfall2024")

def check_auth(username, password):
    """Compare credentials without exposing timing differences."""
    return hmac.compare_digest(username, DEFAULT_USER) and hmac.compare_digest(password, DEFAULT_PASS)

def login_form():
    """Render a focused, professional sign-in screen."""
    left, center, right = st.columns([1, 1.25, 1])
    with center:
        st.space("large")
        st.title("Skyfall AI Pro")
        st.caption("Secure market-intelligence workspace")
        with st.container(border=True):
            st.subheader("Sign in")
            st.caption("Use the account configured for this workspace.")
            with st.form("login_form"):
                username = st.text_input("Username", placeholder="Enter your username")
                password = st.text_input("Password", type="password", placeholder="Enter your password")
                submitted = st.form_submit_button("Sign in", type="primary", width="stretch", icon=":material/login:")
            if submitted:
                if check_auth(username, password):
                    st.session_state.authenticated = True
                    st.session_state.username = username
                    st.rerun()
                st.error("Incorrect username or password.", icon=":material/error:")
        st.caption("Credentials are configured locally and are not displayed in the app.")
# ======================================
# PAGE CONFIG
# ======================================
try:
    logo_path = os.path.join(project_root, "assets", "logo.png")
    logo = Image.open(logo_path)
    has_logo = True
except Exception:
    logo = "🚀"
    has_logo = False

st.set_page_config(
    page_title="Skyfall AI Pro",
    page_icon=logo if has_logo else "🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ======================================
# AUTH GATE
# ======================================
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    login_form()
    st.stop()

# ======================================
# LOGGED IN — MAIN APP
# ======================================
st_autorefresh(interval=10000, key="skyfall_refresh")

mt5_status = "checking"
mt5_message = ""
try:
    from views.mt5_bridge import mt5_init
    mt5_ok, mt5_message = mt5_init()
    mt5_status = "connected" if mt5_ok else "disconnected"
except Exception as e:
    mt5_status = "error"
    mt5_message = str(e)

PAGES = [
    "Dashboard", "Backtesting", "Live trading", "AI analysis", "Portfolio",
    "Reports", "Analytics", "Auto-trade", "Settings",
]
PAGE_DETAILS = {
    "Dashboard": (":material/dashboard:", "Market and account overview"),
    "Backtesting": (":material/history:", "Validate strategies before deployment"),
    "Live trading": (":material/candlestick_chart:", "Monitor execution and live opportunities"),
    "AI analysis": (":material/psychology:", "AI-assisted market intelligence"),
    "Portfolio": (":material/account_balance_wallet:", "Positions, allocation, and exposure"),
    "Reports": (":material/description:", "Performance and trading activity"),
    "Analytics": (":material/analytics:", "Signals, patterns, and market context"),
    "Auto-trade": (":material/smart_toy:", "Automation controls and safeguards"),
    "Settings": (":material/settings:", "Workspace, broker, and risk preferences"),
}
st.session_state.current_page = st.session_state.get("current_page", PAGES[0])
if st.session_state.current_page not in PAGES:
    st.session_state.current_page = PAGES[0]

# ======================================
# WORKSPACE SHELL
# ======================================

with st.sidebar:
    if has_logo:
        st.image(logo_path, width=210)
    st.title("Skyfall AI")
    st.caption("Professional trading intelligence")
    st.badge("Private workspace", icon=":material/lock:", color="blue")
    st.space("small")
    st.selectbox("Workspace", PAGES, key="current_page")

    st.subheader("System health")
    if mt5_status == "connected":
        st.badge("MT5 connected", icon=":material/check_circle:", color="green")
    elif mt5_status == "disconnected":
        st.badge("MT5 attention required", icon=":material/warning:", color="orange")
    else:
        st.badge("MT5 unavailable", icon=":material/error:", color="red")
    with st.expander("Connection details"):
        st.write(mt5_message or "Checking terminal connection.")

    st.space("small")
    st.caption(f"Signed in as {st.session_state.get('username', 'User')}")
    if st.button("Sign out", icon=":material/logout:", width="stretch"):
        st.session_state.authenticated = False
        st.session_state.username = None
        st.rerun()
    st.caption("Skyfall AI Pro · v2.0")

page = st.session_state.current_page
page_icon, page_subtitle = PAGE_DETAILS[page]
st.title("𝓢𝒌𝔂𝒇𝒶𝓁𝓁", text_alignment="center")
st.caption("By Myles Y · AI trading intelligence", text_alignment="center")
st.space("small")
with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
    st.title(f"{page_icon} {page}")
    if mt5_status == "connected":
        st.badge("Live terminal", icon=":material/bolt:", color="green")
    else:
        st.badge("Terminal needs attention", icon=":material/pending:", color="orange")
st.caption(f"{page_subtitle} · Refreshes every 10 seconds")
# ======================================
# AUTO-TRADE LOOP
# ======================================
try:
    from views.auto_trade import auto_trade_loop
    auto_trade_loop()
except Exception:
    pass

# ======================================
# PAGE ROUTING
# ======================================
page = st.session_state.current_page

if page == "Dashboard":
    from views import dashboard
    dashboard.render()
elif page == "Backtesting":
    from views import backtesting
    backtesting.render()
elif page == "Live trading":
    from views import trading
    trading.render()
elif page == "AI analysis":
    from views import ai_center
    ai_center.render()
elif page == "Portfolio":
    from views import portfolio
    portfolio.render()
elif page == "Reports":
    from views import reports
    reports.render()
elif page == "Analytics":
    from views import analytics
    analytics.render()
elif page == "Auto-trade":
    from views import auto_trade
    auto_trade.render()
elif page == "Settings":
    from views import settings
    settings.render()

st.markdown('<div style="height:80px;"></div>', unsafe_allow_html=True)




