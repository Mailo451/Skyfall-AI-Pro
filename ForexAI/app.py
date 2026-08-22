import sys, os
project_root = os.path.dirname(os.path.abspath(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

import streamlit as st
from PIL import Image
from streamlit_autorefresh import st_autorefresh

# ======================================
# AUTH CONFIG
# ======================================
DEFAULT_USER = os.getenv("SKYFALL_USER", "admin")
DEFAULT_PASS = os.getenv("SKYFALL_PASS", "skyfall2024")

def check_auth(username, password):
    return username == DEFAULT_USER and password == DEFAULT_PASS

def login_form():
    """Render centered login screen."""
    st.markdown("""
    <style>
    .login-container {
        max-width: 420px;
        margin: 8vh auto 0 auto;
        background: linear-gradient(145deg, #1E293B 0%, #0F172A 100%);
        border: 1px solid #1E3A5F;
        border-radius: 1rem;
        padding: 2.5rem;
        box-shadow: 0 20px 60px rgba(0,0,0,0.5);
    }
    .login-logo { text-align: center; font-size: 4rem; margin-bottom: 0.5rem; }
    .login-title { text-align: center; color: #38BDF8; font-size: 1.75rem; font-weight: 700; margin-bottom: 0.25rem; }
    .login-subtitle { text-align: center; color: #64748B; font-size: 0.9rem; margin-bottom: 2rem; }
    .login-input > div > div > input {
        background-color: #0B0F19 !important; border: 1px solid #1E3A5F !important;
        color: #F1F5F9 !important; border-radius: 0.5rem !important; min-height: 48px !important;
    }
    .login-input > div > label { color: #94A3B8 !important; font-size: 0.85rem !important; }
    .login-btn > button {
        width: 100% !important; min-height: 52px !important;
        background: linear-gradient(135deg, #0EA5E9 0%, #38BDF8 100%) !important;
        color: #0F172A !important; font-weight: 700 !important; font-size: 1.1rem !important;
        border: none !important; border-radius: 0.5rem !important; margin-top: 1rem !important;
    }
    .login-error {
        background: rgba(239,68,68,0.1); border: 1px solid rgba(239,68,68,0.3);
        color: #EF4444; padding: 0.75rem 1rem; border-radius: 0.5rem;
        text-align: center; font-size: 0.9rem; margin-top: 1rem;
    }
    .login-footer { text-align: center; color: #475569; font-size: 0.75rem; margin-top: 2rem; }
    [data-testid="stSidebar"] { display: none !important; }
    .main .block-container { padding-top: 2rem !important; max-width: 100% !important; }
    </style>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 3, 1])
    with col2:
        st.markdown("""
        <div class="login-container">
            <div class="login-logo">🚀</div>
            <div class="login-title">Skyfall AI Pro</div>
            <div class="login-subtitle">Secure Trading Terminal</div>
        """, unsafe_allow_html=True)

        with st.form(key="login_form", clear_on_submit=False):
            st.markdown('<div class="login-input">', unsafe_allow_html=True)
            username = st.text_input("Username", placeholder="admin")
            st.markdown('</div>', unsafe_allow_html=True)

            st.markdown('<div class="login-input">', unsafe_allow_html=True)
            password = st.text_input("Password", type="password", placeholder="••••••••")
            st.markdown('</div>', unsafe_allow_html=True)

            st.markdown('<div class="login-btn">', unsafe_allow_html=True)
            submitted = st.form_submit_button("🔐 Sign In")
            st.markdown('</div>', unsafe_allow_html=True)

        if submitted:
            if check_auth(username, password):
                st.session_state.authenticated = True
                st.session_state.username = username
                st.rerun()
            else:
                st.markdown('<div class="login-error">⚠️ Invalid username or password</div>', unsafe_allow_html=True)

        st.markdown("""
            <div class="login-footer">
                Default: admin / skyfall2024<br>
                Change in .env: SKYFALL_USER / SKYFALL_PASS
            </div>
        </div>
        """, unsafe_allow_html=True)

# ======================================
# PAGE CONFIG
# ======================================
try:
    logo = Image.open("assets/logo.png")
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
    "🏠 Dashboard", "📊 Backtesting", "🤖 Live Trading",
    "🧠 AI Analysis", "💼 Portfolio", "📑 Reports",
    "📈 Analytics", "🤖 Auto-Trade", "⚙ Settings"
]

if "current_page" not in st.session_state:
    st.session_state.current_page = PAGES[0]

# ======================================
# THEME CSS
# ======================================
st.markdown("""
<style>
.stApp { background-color: #0B0F19 !important; }
.main .block-container h1, .main .block-container h2, .main .block-container h3 { color: #F1F5F9 !important; }
.main .block-container p { color: #94A3B8 !important; }
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0F172A 0%, #1E293B 100%) !important;
    border-right: 1px solid #1E3A5F !important;
}
[data-testid="stMetric"] {
    background: linear-gradient(145deg, #1E293B 0%, #0F172A 100%) !important;
    border: 1px solid #1E3A5F !important;
    border-radius: 0.75rem !important;
    padding: 1.25rem !important;
}
[data-testid="stMetric"] label { color: #64748B !important; font-size: 0.75rem !important; text-transform: uppercase !important; }
[data-testid="stMetric"] .css-1wivap2 { color: #F1F5F9 !important; font-size: 1.75rem !important; font-weight: 700 !important; }
.stButton > button {
    background: linear-gradient(135deg, #0EA5E9 0%, #38BDF8 100%) !important;
    color: #0F172A !important; border: none !important; border-radius: 0.5rem !important;
    font-weight: 600 !important; min-height: 44px !important;
}
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #0B0F19; }
::-webkit-scrollbar-thumb { background: #1E3A5F; border-radius: 3px; }
@media (max-width: 768px) {
    [data-testid="stSidebar"] { display: none !important; width: 0 !important; min-width: 0 !important; }
    .main .block-container { padding-left: 0.75rem !important; padding-right: 0.75rem !important; padding-bottom: 90px !important; max-width: 100% !important; }
    .stButton > button { min-height: 52px !important; font-size: 1.05rem !important; }
    .stSelectbox > div > div { min-height: 48px !important; }
    .stNumberInput > div > div > input { min-height: 48px !important; }
    .main .block-container h1 { font-size: 1.4rem !important; }
    .main .block-container h2 { font-size: 1.2rem !important; }
    [data-testid="stMetric"] { padding: 0.875rem !important; }
    [data-testid="stMetric"] .css-1wivap2 { font-size: 1.4rem !important; }
    .streamlit-expanderHeader { font-size: 1rem !important; }
    [data-testid="stTabs"] [role="tablist"] { overflow-x: auto !important; }
}
</style>
""", unsafe_allow_html=True)

# ======================================
# SIDEBAR
# ======================================
if has_logo:
    st.sidebar.image(logo, width=180)
else:
    st.sidebar.markdown("<h1 style='text-align:center;font-size:3rem;margin:0;'>🚀</h1>", unsafe_allow_html=True)

st.sidebar.markdown("""
    <h2 style='text-align:center;color:#38BDF8;margin-top:0.5rem;margin-bottom:0;'>Skyfall AI Pro</h2>
    <p style='text-align:center;color:#64748B;font-size:0.8rem;margin-top:0.25rem;'>v2.0.0</p>
""", unsafe_allow_html=True)

st.sidebar.markdown("---")

st.sidebar.markdown(f"""
    <div style="text-align:center;margin-bottom:1rem;">
        <span style="background:#1E3A5F;color:#38BDF8;padding:0.35rem 0.9rem;border-radius:1rem;font-size:0.8rem;font-weight:600;">
            👤 {st.session_state.get('username', 'User')}
        </span>
    </div>
""", unsafe_allow_html=True)

page = st.sidebar.radio(
    "Navigation",
    PAGES,
    index=PAGES.index(st.session_state.current_page)
)
st.session_state.current_page = page

st.sidebar.markdown("---")
st.sidebar.markdown("#### 📡 Status")
if mt5_status == "connected":
    st.sidebar.success(f"🟢 MT5: {mt5_message}")
elif mt5_status == "disconnected":
    st.sidebar.warning(f"🟡 MT5: {mt5_message}")
else:
    st.sidebar.error(f"🔴 MT5: {mt5_message}")

st.sidebar.markdown("💰 **Balance:** `$10,423.56`")
st.sidebar.markdown("📈 **Equity:** `$10,456.78`")
st.sidebar.markdown("---")

if st.sidebar.button("🚪 Logout", use_container_width=True):
    st.session_state.authenticated = False
    st.session_state.username = None
    st.rerun()

st.sidebar.caption("© 2024 Skyfall AI Pro")

# ======================================
# TOP NAV
# ======================================
nav_col1, nav_col2 = st.columns([1, 3])
with nav_col1:
    st.markdown(f"<h1 style='margin:0;font-size:1.5rem;'>{page.split()[0]}</h1>", unsafe_allow_html=True)
with nav_col2:
    selected_page = st.selectbox(
        "📱 Menu", PAGES,
        index=PAGES.index(st.session_state.current_page),
        label_visibility="collapsed"
    )
    if selected_page != st.session_state.current_page:
        st.session_state.current_page = selected_page
        st.rerun()

st.markdown("---")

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

if page == "🏠 Dashboard":
    from views import dashboard
    dashboard.render()
elif page == "📊 Backtesting":
    from views import backtesting
    backtesting.render()
elif page == "🤖 Live Trading":
    from views import trading
    trading.render()
elif page == "🧠 AI Analysis":
    from views import ai_center
    ai_center.render()
elif page == "💼 Portfolio":
    from views import portfolio
    portfolio.render()
elif page == "📑 Reports":
    from views import reports
    reports.render()
elif page == "📈 Analytics":
    from views import analytics
    analytics.render()
elif page == "🤖 Auto-Trade":
    from views import auto_trade
    auto_trade.render()
elif page == "⚙ Settings":
    from views import settings
    settings.render()

st.markdown('<div style="height:80px;"></div>', unsafe_allow_html=True)