"""Skyfall AI Pro v2 - Auto Trading Bot"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from ui.components import page_header, section_header, info_card
from views.mt5_bridge import get_price, send_order, get_account
from data.live_data import get_live_ohlc, symbol_to_yahoo
from data.ai_client import analyze_market


def render():
    page_header("🤖", "Auto Trading", "Hands-free AI-powered trade execution")

    # ── Session State Defaults ─────────────────────────────
    defaults = {
        "at_enabled": False,
        "at_symbol": "EURUSD",
        "at_lot": 0.1,
        "at_strategy": "AI Signal",
        "at_confidence": 75,
        "at_max_daily": 5,
        "at_max_loss": 100.0,
        "at_cooldown": 5,
        "at_sl": 50,
        "at_tp": 100,
        "at_log": [],
        "at_last_check": None,
        "at_daily_count": 0,
        "at_daily_loss": 0.0,
        "at_last_trade_time": None,
        "at_status": "Idle",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

    # ── Master Toggle ──────────────────────────────────────
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        st.markdown("### ⚡ Auto-Trade Status")
    with col2:
        if st.session_state.at_enabled:
            st.error("🔴 RUNNING", icon="⚠️")
        else:
            st.success("🟢 STOPPED")
    with col3:
        btn_label = "⏹ Stop Bot" if st.session_state.at_enabled else "▶ Start Bot"
        if st.button(btn_label, use_container_width=True, type="primary" if not st.session_state.at_enabled else "secondary"):
            st.session_state.at_enabled = not st.session_state.at_enabled
            st.session_state.at_status = "Running" if st.session_state.at_enabled else "Stopped"
            st.rerun()

    if st.session_state.at_enabled:
        st.warning(
            "⚠️ **Auto-Trade is ACTIVE.** The bot will execute real trades on your MT5 account. "
            "Ensure you are on a **demo account** and monitor closely.",
            icon="🔥",
        )

    st.markdown("---")

    # ── Configuration ──────────────────────────────────────
    section_header("⚙️ Strategy Configuration")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.session_state.at_symbol = st.selectbox(
            "Symbol", ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD", "AUDUSD"],
            index=["EURUSD", "GBPUSD", "USDJPY", "XAUUSD", "AUDUSD"].index(st.session_state.at_symbol),
        )
    with c2:
        st.session_state.at_strategy = st.selectbox(
            "Strategy", ["AI Signal", "MA Crossover", "RSI Reversal"], index=0
        )
    with c3:
        st.session_state.at_lot = st.number_input("Lot Size", 0.01, 10.0, st.session_state.at_lot, 0.01)
    with c4:
        st.session_state.at_confidence = st.slider("Min Confidence %", 50, 99, st.session_state.at_confidence)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.session_state.at_max_daily = st.number_input("Max Daily Trades", 1, 50, st.session_state.at_max_daily)
    with c2:
        st.session_state.at_max_loss = st.number_input("Max Daily Loss ($)", 10.0, 5000.0, st.session_state.at_max_loss, 10.0)
    with c3:
        st.session_state.at_cooldown = st.number_input("Cooldown (min)", 1, 60, st.session_state.at_cooldown)
    with c4:
        st.session_state.at_sl = st.number_input("SL (pips)", 10, 200, st.session_state.at_sl)

    st.markdown("---")

    # ── Safety Status ──────────────────────────────────────
    section_header("🛡️ Safety Limits")
    sc1, sc2, sc3, sc4 = st.columns(4)
    with sc1:
        st.metric("Trades Today", st.session_state.at_daily_count, f"/{st.session_state.at_max_daily}")
    with sc2:
        st.metric("Daily Loss", f"${st.session_state.at_daily_loss:.2f}", f"max ${st.session_state.at_max_loss:.0f}")
    with sc3:
        last = st.session_state.at_last_trade_time
        ago = "Never" if last is None else f"{(datetime.now() - last).seconds // 60}m ago"
        st.metric("Last Trade", ago)
    with sc4:
        st.metric("Bot Status", st.session_state.at_status)

    st.markdown("---")

    # ── Manual Trigger (for testing) ───────────────────────
    section_header("🧪 Manual Test")
    if st.button("🔍 Run Signal Check Now", use_container_width=True, type="primary"):
        with st.spinner("Analyzing market..."):
            signal = _check_signal()
            if signal:
                st.success(f"Signal: **{signal['signal']}** | Confidence: {signal.get('confidence', 'N/A')}%")
                if signal["signal"] in ("BUY", "SELL"):
                    if st.button(f"✅ Execute {signal['signal']} {st.session_state.at_lot} lot", type="primary"):
                        _execute_trade(signal["signal"])
            else:
                st.info("No signal generated (check Ollama connection)")

    st.markdown("---")

    # ── Activity Log ───────────────────────────────────────
    section_header("📜 Trade Log")
    if st.session_state.at_log:
        log_df = pd.DataFrame(st.session_state.at_log[::-1])
        st.dataframe(log_df, use_container_width=True, hide_index=True)
    else:
        info_card("No Trades Yet", "Auto-trade activity will appear here.", icon="📭")

    # ── Reset Daily Counters ───────────────────────────────
    with st.expander("🔄 Reset Counters"):
        if st.button("Reset Daily Stats", use_container_width=True):
            st.session_state.at_daily_count = 0
            st.session_state.at_daily_loss = 0.0
            st.success("Counters reset!")


# ── Signal Engine ─────────────────────────────────────────
def _check_signal():
    """Check for a trading signal based on selected strategy."""
    symbol = st.session_state.at_symbol

    try:
        ohlc = get_live_ohlc(symbol_to_yahoo(symbol), period="2d", interval="15m")
        if ohlc is None or len(ohlc) < 20:
            return None

        latest = ohlc.iloc[-1]
        prev = ohlc.iloc[-5] if len(ohlc) > 5 else ohlc.iloc[0]

        # ── AI Signal Strategy ─────────────────────────────
        if st.session_state.at_strategy == "AI Signal":
            price_data = {
                "close": round(latest["close"], 5),
                "high": round(latest["high"], 5),
                "low": round(latest["low"], 5),
                "volume_trend": "Up" if latest["volume"] > prev["volume"] else "Down",
            }
            analysis = analyze_market(symbol, price_data, "M15")
            parsed = {}
            for line in analysis.split("\n"):
                if ":" in line:
                    k, v = line.split(":", 1)
                    parsed[k.strip().upper()] = v.strip()

            confidence_str = parsed.get("CONFIDENCE", "0").replace("%", "")
            try:
                confidence = int(confidence_str)
            except ValueError:
                confidence = 0

            signal = parsed.get("SIGNAL", "WAIT")
            if signal in ("BUY", "SELL") and confidence >= st.session_state.at_confidence:
                return {"signal": signal, "confidence": confidence, "reason": parsed.get("REASONING", "AI signal")}
            return {"signal": "WAIT", "confidence": confidence}

        # ── MA Crossover Strategy ──────────────────────────
        elif st.session_state.at_strategy == "MA Crossover":
            ohlc["ma_fast"] = ohlc["close"].rolling(10).mean()
            ohlc["ma_slow"] = ohlc["close"].rolling(30).mean()
            if len(ohlc) < 30:
                return {"signal": "WAIT"}
            curr = ohlc.iloc[-1]
            prev_bar = ohlc.iloc[-2]
            if prev_bar["ma_fast"] <= prev_bar["ma_slow"] and curr["ma_fast"] > curr["ma_slow"]:
                return {"signal": "BUY", "confidence": 80, "reason": "MA10 crossed above MA30"}
            if prev_bar["ma_fast"] >= prev_bar["ma_slow"] and curr["ma_fast"] < curr["ma_slow"]:
                return {"signal": "SELL", "confidence": 80, "reason": "MA10 crossed below MA30"}
            return {"signal": "WAIT", "confidence": 0}

        # ── RSI Strategy ───────────────────────────────────
        elif st.session_state.at_strategy == "RSI Reversal":
            delta = ohlc["close"].diff()
            gain = delta.clip(lower=0)
            loss = (-delta).clip(lower=0)
            avg_gain = gain.rolling(14).mean()
            avg_loss = loss.rolling(14).mean()
            rs = avg_gain / avg_loss
            rsi = 100 - (100 / (1 + rs))
            if len(rsi) < 14:
                return {"signal": "WAIT"}
            curr_rsi = rsi.iloc[-1]
            if curr_rsi < 30:
                return {"signal": "BUY", "confidence": min(100, int(100 - curr_rsi)), "reason": f"RSI oversold ({curr_rsi:.1f})"}
            if curr_rsi > 70:
                return {"signal": "SELL", "confidence": min(100, int(curr_rsi)), "reason": f"RSI overbought ({curr_rsi:.1f})"}
            return {"signal": "WAIT", "confidence": int(curr_rsi)}

    except Exception as e:
        st.session_state.at_status = f"Error: {e}"
        return None

    return {"signal": "WAIT"}


def _execute_trade(side):
    """Execute a trade and log it."""
    symbol = st.session_state.at_symbol
    lots = st.session_state.at_lot
    sl = st.session_state.at_sl

    res = send_order(symbol, side, lots, sl=sl, tp=sl * 2)
    now = datetime.now()

    log_entry = {
        "time": now.strftime("%Y-%m-%d %H:%M:%S"),
        "symbol": symbol,
        "side": side,
        "lot": lots,
        "result": "SUCCESS" if res["ok"] else "FAILED",
        "detail": res.get("msg", res.get("err", "Unknown")),
    }

    st.session_state.at_log.append(log_entry)
    st.session_state.at_last_trade_time = now
    st.session_state.at_daily_count += 1

    if not res["ok"]:
        st.session_state.at_status = f"Error: {res['err']}"
    else:
        st.session_state.at_status = f"Executed {side} {lots} lot {symbol}"

    return res


# ── Auto-Trade Loop (called from app.py) ──────────────────
def auto_trade_loop():
    """Run one iteration of the auto-trade loop. Called by app.py on refresh."""
    if not st.session_state.get("at_enabled", False):
        return

    now = datetime.now()

    # Reset daily counters at midnight
    if st.session_state.get("at_last_check") and st.session_state.at_last_check.date() != now.date():
        st.session_state.at_daily_count = 0
        st.session_state.at_daily_loss = 0.0

    st.session_state.at_last_check = now

    # Check cooldown
    last = st.session_state.get("at_last_trade_time")
    if last and (now - last) < timedelta(minutes=st.session_state.at_cooldown):
        return

    # Check daily limits
    if st.session_state.at_daily_count >= st.session_state.at_max_daily:
        st.session_state.at_status = "Daily trade limit reached"
        return

    if st.session_state.at_daily_loss >= st.session_state.at_max_loss:
        st.session_state.at_status = "Daily loss limit reached"
        return

    # Check account
    acct = get_account()
    if acct["balance"] <= 0:
        st.session_state.at_status = "Insufficient balance"
        return

    # Run signal
    signal = _check_signal()
    if signal and signal.get("signal") in ("BUY", "SELL"):
        st.session_state.at_status = f"Signal: {signal['signal']} ({signal.get('confidence', 0)}%)"
        _execute_trade(signal["signal"])
    else:
        st.session_state.at_status = "Scanning... no signal"