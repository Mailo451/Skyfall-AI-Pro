import streamlit as st
from streamlit_autorefresh import st_autorefresh
from PIL import Image

# PAGE CONFIG — MUST BE FIRST
try:
    logo = Image.open("assets/logo.png")
    has_logo = True
except:
    logo = "🚀"
    has_logo = False

st.set_page_config(
    page_title="Skyfall AI Pro",
    page_icon=logo if has_logo else "🚀",
    layout="wide",
    initial_sidebar_state="expanded"
    # Auto-refresh every 10 seconds for live data
)
st_autorefresh(
    interval=10000, key="skyfall_refresh")


# SIDEBAR
if has_logo:
    st.sidebar.image(logo, width=180)
else:
    st.sidebar.markdown("<h1 style='text-align:center;font-size:3rem;margin:0;'>🚀</h1>", unsafe_allow_html=True)

st.sidebar.markdown("""
    <h2 style='text-align:center;color:#38BDF8;margin-top:0.5rem;margin-bottom:0;'>Skyfall AI Pro</h2>
    <p style='text-align:center;color:#64748B;font-size:0.8rem;margin-top:0.25rem;'>v2.0.0</p>
""", unsafe_allow_html=True)
st.sidebar.markdown("---")

page = st.sidebar.radio("Navigation", [
    "🏠 Dashboard",
    "🤖 Live Trading",
    "💼 Portfolio",
    "🧠 AI Analysis",
    "📊 Backtesting",
    "📈 Analytics",
    "⚙ Settings"
])

st.sidebar.markdown("---")
st.sidebar.markdown("#### 📡 Status")

from data.mt5_connector import is_connected as mt5_connected
from data.ai_engine import is_ollama_running

if mt5_connected():
    st.sidebar.success("🟢 MT5")
else:
    st.sidebar.info("🟡 MT5")

if is_ollama_running():
    st.sidebar.success("🟢 Ollama")
else:
    st.sidebar.info("🟡 Ollama")

st.sidebar.markdown("---")
st.sidebar.caption("© 2024 Skyfall AI Pro")

# DARK THEME CSS
st.markdown("""
<style>
.stApp { background-color: #0B0F19 !important; }
.main .block-container h1, .main .block-container h2, .main .block-container h3,
.main .block-container h4, .main .block-container h5, .main .block-container h6 {
    color: #F1F5F9 !important; font-weight: 600 !important;
}
.main .block-container p, .main .block-container div { color: #94A3B8 !important; }
[data-testid="stMetric"] {
    background: linear-gradient(145deg, #1E293B 0%, #0F172A 100%) !important;
    border: 1px solid #1E3A5F !important; border-radius: 0.75rem !important; padding: 1.25rem !important;
}
[data-testid="stMetric"] label {
    color: #64748B !important; font-size: 0.75rem !important; font-weight: 500 !important;
    text-transform: uppercase !important; letter-spacing: 0.05em !important;
}
[data-testid="stMetric"] .css-1wivap2 {
    color: #F1F5F9 !important; font-size: 1.75rem !important; font-weight: 700 !important;
}
.stButton > button {
    background: linear-gradient(135deg, #0EA5E9 0%, #38BDF8 100%) !important;
    color: #0F172A !important; border: none !important; border-radius: 0.5rem !important;
    font-weight: 600 !important;
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0F172A 0%, #1E293B 100%) !important;
    border-right: 1px solid #1E3A5F !important;
}
[data-testid="stSidebar"] .stRadio label {
    color: #94A3B8 !important; font-size: 0.9rem !important; font-weight: 500 !important;
    padding: 0.6rem 1rem !important; border-radius: 0.5rem !important;
}
[data-testid="stSidebar"] .stRadio label:hover {
    background-color: rgba(56, 189, 248, 0.1) !important; color: #38BDF8 !important;
}
[data-testid="stSidebar"] .stRadio > div[role="radiogroup"] > label[data-baseweb="radio"][aria-checked="true"] {
    background: linear-gradient(90deg, rgba(56,189,248,0.2) 0%, rgba(56,189,248,0.05) 100%) !important;
    color: #38BDF8 !important; font-weight: 600 !important; border-left: 3px solid #38BDF8 !important;
}
[data-testid="stSidebar"] .stRadio > div[role="radiogroup"] > label > div:first-child { display: none !important; }
.stTextInput > div > div, .stNumberInput > div > div, .stSelectbox > div > div {
    background-color: #1E293B !important; border-color: #1E3A5F !important;
    color: #F1F5F9 !important; border-radius: 0.5rem !important;
}
[data-testid="stDataFrame"] { border-radius: 0.75rem !important; border: 1px solid #1E3A5F !important; }
[data-testid="stExpander"] {
    background-color: #1E293B !important; border: 1px solid #1E3A5F !important;
    border-radius: 0.75rem !important;
}
.stTabs [data-baseweb="tab-list"] {
    background-color: #1E293B !important; border-radius: 0.5rem !important; padding: 0.25rem !important;
}
.stTabs [data-baseweb="tab"] { color: #94A3B8 !important; font-weight: 500 !important; border-radius: 0.375rem !important; }
.stTabs [data-baseweb="tab"][aria-selected="true"] { background-color: #38BDF8 !important; color: #0F172A !important; }
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: #0B0F19; }
::-webkit-scrollbar-thumb { background: #1E3A5F; border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: #38BDF8; }
hr { border-color: #1E3A5F !important; margin: 1.5rem 0 !important; }
</style>
""", unsafe_allow_html=True)

# PAGE ROUTING
if page == "🏠 Dashboard":
    from views import dashboard
    dashboard.render_page()

elif page == "🤖 Live Trading":
    from views import trading
    trading.render_page()

elif page == "💼 Portfolio":
    from views import portfolio
    portfolio.render_page()

elif page == "🧠 AI Analysis":
    from views import ai_center
    ai_center.render_page()

elif page == "📊 Backtesting":
    from views.backtesting import render
    render()

elif page == "📈 Analytics":
    from views import analytics
    analytics.render_page()

elif page == "⚙ Settings":
    from views import settings
    settings.render_page()