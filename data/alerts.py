"""Skyfall AI Pro v2 - Sound & Visual Alerts"""

import streamlit as st

def play_alert(alert_type="notification", message=""):
    """Play a sound alert and show a toast notification.
    
    alert_type: 'buy', 'sell', or 'notification'
    message: Optional message to display
    """
    colors = {
        "buy": ("#22C55E", "rgba(34,197,94,0.15)", "📈"),
        "sell": ("#EF4444", "rgba(239,68,68,0.15)", "📉"),
        "notification": ("#38BDF8", "rgba(56,189,248,0.15)", "🔔"),
    }
    fg, bg, icon = colors.get(alert_type, colors["notification"])
    
    # Toast notification (top-right corner)
    st.markdown(f"""
        <div style="position:fixed;top:20px;right:20px;z-index:9999;
            background-color:{bg};border:1px solid {fg};border-radius:0.75rem;
            padding:1rem 1.5rem;min-width:250px;box-shadow:0 8px 32px rgba(0,0,0,0.4);
            animation:slideIn 0.3s ease;">
            <div style="display:flex;align-items:center;gap:0.75rem;">
                <span style="font-size:1.5rem;">{icon}</span>
                <div>
                    <div style="color:{fg};font-weight:700;font-size:1rem;">{alert_type.upper()} ALERT</div>
                    <div style="color:#F1F5F9;font-size:0.9rem;">{message}</div>
                </div>
            </div>
        </div>
        <style>
            @keyframes slideIn {{
                from {{ transform: translateX(100%); opacity: 0; }}
                to {{ transform: translateX(0); opacity: 1; }}
            }}
        </style>
    """, unsafe_allow_html=True)
    
    # Browser beep via JavaScript
    st.markdown("""
        <script>
            (function() {
                const ctx = new (window.AudioContext || window.webkitAudioContext)();
                const osc = ctx.createOscillator();
                const gain = ctx.createGain();
                osc.connect(gain);
                gain.connect(ctx.destination);
                osc.frequency.value = 800;
                gain.gain.value = 0.1;
                osc.start();
                osc.stop(ctx.currentTime + 0.15);
            })();
        </script>
    """, unsafe_allow_html=True)


def alert_settings_ui():
    """Render alert configuration UI."""
    st.markdown("### 🔊 Alert Settings")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.toggle("Buy Signals", value=True, key="alert_buy")
    with col2:  # <-- FIXED: was 'c2'
        st.toggle("Sell Signals", value=True, key="alert_sell")
    with col3:
        st.toggle("Price Levels", value=False, key="alert_price")
    
    col1, col2 = st.columns(2)
    with col1:
        st.slider("Alert Volume", 0, 100, 70, key="alert_volume")
    with col2:
        st.number_input("Cooldown (seconds)", 5, 300, 30, key="alert_cooldown")