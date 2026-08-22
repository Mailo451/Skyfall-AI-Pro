"""Skyfall AI Pro v2 - Auto Trading Bot.

This page can place real orders. Keep auto-trading disabled until the MT5
terminal is connected to a demo account and the configuration has been tested.
"""

from datetime import datetime, timedelta, timezone

import pandas as pd
import streamlit as st

from data.ai_client import analyze_market
from data.live_data import get_live_ohlc, symbol_to_yahoo
from ui.components import info_card, page_header, section_header
from views.mt5_bridge import get_account, send_order


SYMBOLS = ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD", "AUDUSD"]
STRATEGIES = ["AI Signal", "MA Crossover", "RSI Reversal"]
SESSIONS = ["24/7", "London (08:00-17:00 UTC)", "New York (13:00-22:00 UTC)", "Asian (00:00-09:00 UTC)", "Custom"]
DAYS = {"Mon": 0, "Tue": 1, "Wed": 2, "Thu": 3, "Fri": 4, "Sat": 5, "Sun": 6}


def _initialize_state():
    defaults = {
        "at_enabled": False, "at_symbol": "EURUSD", "at_lot": 0.1,
        "at_strategy": "AI Signal", "at_confidence": 75, "at_max_daily": 5,
        "at_max_loss": 100.0, "at_cooldown": 5, "at_sl": 50, "at_tp": 100,
        "at_log": [], "at_last_check": None, "at_next_check": None,
        "at_daily_count": 0, "at_daily_loss": 0.0, "at_last_trade_time": None,
        "at_status": "Idle", "at_session": "24/7", "at_custom_start": "08:00",
        "at_custom_end": "17:00", "at_days": [0, 1, 2, 3, 4],
        "at_telegram_token": "", "at_telegram_chat": "", "at_manual_signal": None,
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def render():
    _initialize_state()
    _reset_daily_counters_if_needed()
    

    left, middle, right = st.columns([2, 1, 1], vertical_alignment="center")
    with left:
        st.subheader("Auto-trade status")
    with middle:
        if st.session_state.at_enabled:
            st.error(":material/warning: Running")
        else:
            st.success(":material/check_circle: Stopped")
    with right:
        if st.button(
            "Stop bot" if st.session_state.at_enabled else "Start bot",
            key="at_toggle_button",
            type="secondary" if st.session_state.at_enabled else "primary",
            width="stretch",
        ):
            st.session_state.at_enabled = not st.session_state.at_enabled
            st.session_state.at_status = "Running" if st.session_state.at_enabled else "Stopped"
            st.rerun()

    if st.session_state.at_enabled:
        st.warning(
            "Auto-trading is active and may place real MT5 orders. Use a demo account and monitor it closely.",
            icon=":material/local_fire_department:",
        )

    section_header(":material/tune:", "Strategy configuration")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.selectbox("Symbol", SYMBOLS, key="at_symbol")
    with c2:
        st.selectbox("Strategy", STRATEGIES, key="at_strategy")
    with c3:
        st.number_input("Lot size", min_value=0.01, max_value=10.0, step=0.01, key="at_lot")
    with c4:
        st.slider("Minimum confidence", min_value=50, max_value=99, key="at_confidence", format="%d%%")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.number_input("Max daily trades", min_value=1, max_value=50, step=1, key="at_max_daily")
    with c2:
        st.number_input("Max daily loss ($)", min_value=10.0, max_value=5000.0, step=10.0, key="at_max_loss")
    with c3:
        st.number_input("Check interval (minutes)", min_value=1, max_value=60, step=1, key="at_cooldown")
    with c4:
        st.number_input("Stop loss (pips)", min_value=10, max_value=200, step=1, key="at_sl")

    section_header(":material/calendar_month:", "Trading schedule (UTC)")
    c1, c2 = st.columns(2)
    with c1:
        st.selectbox("Session", SESSIONS, key="at_session")
    with c2:
        selected_days = st.multiselect(
            "Active days", list(DAYS), default=[day for day, number in DAYS.items() if number in st.session_state.at_days]
        )
        st.session_state.at_days = [DAYS[day] for day in selected_days]
    if st.session_state.at_session == "Custom":
        c1, c2 = st.columns(2)
        with c1:
            st.text_input("Start time (HH:MM)", key="at_custom_start")
        with c2:
            st.text_input("End time (HH:MM)", key="at_custom_end")

    if _is_within_schedule():
        st.success("Currently inside the selected trading hours.")
    else:
        st.info("Currently outside the selected trading hours; the bot will wait.")

    section_header(":material/notifications:", "Telegram alerts")
    c1, c2 = st.columns(2)
    with c1:
        st.text_input("Bot token", type="password", placeholder="123456:ABC...", key="at_telegram_token")
    with c2:
        st.text_input("Chat ID", placeholder="123456789", key="at_telegram_chat")
    if st.button("Send test message", key="at_telegram_test", width="stretch"):
        if not st.session_state.at_telegram_token or not st.session_state.at_telegram_chat:
            st.error("Enter both a Telegram bot token and chat ID first.")
        else:
            success, status = _notify_telegram("Test", "Skyfall AI Pro Telegram alerts are working.")
            (st.success if success else st.error)(f"Telegram: {status}")

    section_header(":material/shield:", "Safety limits")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Trades today", st.session_state.at_daily_count, f"/{st.session_state.at_max_daily}")
    with c2:
        st.metric("Daily loss", f"${st.session_state.at_daily_loss:.2f}", f"max ${st.session_state.at_max_loss:.0f}")
    with c3:
        last = st.session_state.at_last_trade_time
        elapsed = "Never" if last is None else f"{int((datetime.now() - last).total_seconds() // 60)}m ago"
        st.metric("Last trade", elapsed)
    with c4:
        st.metric("Bot status", st.session_state.at_status)

    section_header(":material/science:", "Manual signal test")
    if st.button("Run signal check now", key="at_signal_test", type="primary", width="stretch"):
        with st.spinner("Analyzing market..."):
            st.session_state.at_manual_signal = _check_signal()
    _render_manual_signal()

    section_header(":material/receipt_long:", "Trade log")
    if st.session_state.at_log:
        st.dataframe(pd.DataFrame(st.session_state.at_log[::-1]), width="stretch", hide_index=True)
    else:
        info_card("No trades yet", "Auto-trade activity will appear here.", icon=":material/inbox:")

    with st.expander("Reset counters"):
        if st.button("Reset daily stats", key="at_reset_counters", width="stretch"):
            st.session_state.at_daily_count = 0
            st.session_state.at_daily_loss = 0.0
            st.success("Daily statistics reset.")


def _render_manual_signal():
    signal = st.session_state.at_manual_signal
    if not signal:
        return
    if signal.get("signal") not in ("BUY", "SELL"):
        st.info(f"No trade signal. {signal.get('reason', 'Waiting for conditions.')}")
        return
    st.success(f"{signal['signal']} | {signal.get('confidence', 0)}% confidence | {signal.get('reason', '')}")
    c1, c2 = st.columns(2)
    with c1:
        if st.button(f"Execute {signal['signal']}", key="at_manual_execute", type="primary", width="stretch"):
            _execute_trade(signal["signal"])
            st.session_state.at_manual_signal = None
    with c2:
        if st.button("Ignore signal", key="at_manual_ignore", width="stretch"):
            st.session_state.at_manual_signal = None
            st.rerun()


def _reset_daily_counters_if_needed():
    last_check = st.session_state.at_last_check
    if last_check and last_check.date() != datetime.now().date():
        st.session_state.at_daily_count = 0
        st.session_state.at_daily_loss = 0.0


def _parse_time(value):
    try:
        parsed = datetime.strptime(value, "%H:%M").time()
        return parsed.hour * 60 + parsed.minute
    except (TypeError, ValueError):
        return None


def _is_within_schedule(now=None):
    now = now or datetime.now(timezone.utc)
    session = st.session_state.get("at_session", "24/7")
    if session == "24/7":
        return True
    if now.weekday() not in st.session_state.get("at_days", [0, 1, 2, 3, 4]):
        return False
    windows = {
        "London (08:00-17:00 UTC)": (8 * 60, 17 * 60),
        "New York (13:00-22:00 UTC)": (13 * 60, 22 * 60),
        "Asian (00:00-09:00 UTC)": (0, 9 * 60),
    }
    start, end = windows.get(session, (_parse_time(st.session_state.at_custom_start), _parse_time(st.session_state.at_custom_end)))
    if start is None or end is None:
        return False
    current = now.hour * 60 + now.minute
    return start <= current < end if start <= end else current >= start or current < end


def _notify_telegram(title, body):
    try:
        from data.telegram import send_telegram
        return send_telegram(f"<b>{title}</b>\n{body}", st.session_state.at_telegram_token, st.session_state.at_telegram_chat)
    except Exception as exc:
        return False, str(exc)


def _check_signal():
    symbol = st.session_state.at_symbol
    try:
        ohlc = get_live_ohlc(symbol_to_yahoo(symbol), period="3d", interval="15m")
        if ohlc is None or len(ohlc) < 30:
            return {"signal": "WAIT", "reason": "Insufficient market data"}
        if st.session_state.at_strategy == "MA Crossover":
            ohlc["ma_fast"] = ohlc["close"].rolling(10).mean()
            ohlc["ma_slow"] = ohlc["close"].rolling(30).mean()
            previous, current = ohlc.iloc[-2], ohlc.iloc[-1]
            if previous.ma_fast <= previous.ma_slow and current.ma_fast > current.ma_slow:
                return {"signal": "BUY", "confidence": 80, "reason": "MA10 crossed above MA30"}
            if previous.ma_fast >= previous.ma_slow and current.ma_fast < current.ma_slow:
                return {"signal": "SELL", "confidence": 80, "reason": "MA10 crossed below MA30"}
            return {"signal": "WAIT", "confidence": 0, "reason": "No moving-average crossover"}
        if st.session_state.at_strategy == "RSI Reversal":
            delta = ohlc["close"].diff()
            average_gain = delta.clip(lower=0).rolling(14).mean()
            average_loss = (-delta.clip(upper=0)).rolling(14).mean()
            rsi = 100 - (100 / (1 + average_gain / average_loss))
            current_rsi = rsi.iloc[-1]
            if current_rsi < 30:
                return {"signal": "BUY", "confidence": min(100, int(100 - current_rsi)), "reason": f"RSI oversold ({current_rsi:.1f})"}
            if current_rsi > 70:
                return {"signal": "SELL", "confidence": min(100, int(current_rsi)), "reason": f"RSI overbought ({current_rsi:.1f})"}
            return {"signal": "WAIT", "confidence": int(current_rsi), "reason": f"RSI neutral ({current_rsi:.1f})"}

        latest, previous = ohlc.iloc[-1], ohlc.iloc[-5]
        analysis = analyze_market(symbol, {
            "close": round(latest["close"], 5), "high": round(latest["high"], 5),
            "low": round(latest["low"], 5), "volume_trend": "Up" if latest["volume"] > previous["volume"] else "Down",
        }, "M15")
        parsed = {key.strip().upper(): value.strip() for line in analysis.splitlines() if ":" in line for key, value in [line.split(":", 1)]}
        confidence = int(parsed.get("CONFIDENCE", "0").replace("%", "").strip() or 0)
        signal = parsed.get("SIGNAL", "WAIT").upper()
        if signal in ("BUY", "SELL") and confidence >= st.session_state.at_confidence:
            return {"signal": signal, "confidence": confidence, "reason": parsed.get("REASONING", "AI signal")[:120]}
        return {"signal": "WAIT", "confidence": confidence, "reason": "AI confidence is below the threshold"}
    except Exception as exc:
        return {"signal": "WAIT", "reason": f"Signal error: {exc}"}


def _execute_trade(side):
    result = send_order(st.session_state.at_symbol, side, st.session_state.at_lot, sl=st.session_state.at_sl, tp=st.session_state.at_sl * 2)
    now = datetime.now()
    st.session_state.at_log.append({
        "time": now.strftime("%Y-%m-%d %H:%M:%S"), "symbol": st.session_state.at_symbol,
        "side": side, "lot": st.session_state.at_lot, "result": "SUCCESS" if result["ok"] else "FAILED",
        "detail": result.get("msg", result.get("err", "Unknown")),
    })
    st.session_state.at_last_trade_time = now
    st.session_state.at_daily_count += 1
    if result["ok"]:
        st.session_state.at_status = f"Executed {side} {st.session_state.at_lot} lot {st.session_state.at_symbol}"
        _notify_telegram(f"Auto-trade: {side} {st.session_state.at_symbol}", f"Lot: {st.session_state.at_lot}\nSL: {st.session_state.at_sl} pips\nTime: {now:%H:%M:%S}")
    else:
        st.session_state.at_status = f"Order failed: {result.get('err', 'Unknown error')[:80]}"
        _notify_telegram(f"Auto-trade failed: {side} {st.session_state.at_symbol}", f"Error: {result.get('err', 'Unknown error')}\nTime: {now:%H:%M:%S}")
    return result


def auto_trade_loop():
    """Run one non-blocking auto-trade iteration; called by app.py on refresh."""
    _initialize_state()
    if not st.session_state.at_enabled:
        return
    _reset_daily_counters_if_needed()
    now = datetime.now()
    next_check = st.session_state.at_next_check
    if next_check and now < next_check:
        return
    st.session_state.at_next_check = now + timedelta(minutes=st.session_state.at_cooldown)
    if not _is_within_schedule():
        st.session_state.at_status = "Outside trading hours"
        return
    if st.session_state.at_daily_count >= st.session_state.at_max_daily:
        st.session_state.at_status = "Daily trade limit reached"
        return
    if st.session_state.at_daily_loss >= st.session_state.at_max_loss:
        st.session_state.at_status = "Daily loss limit reached"
        return
    try:
        if get_account()["balance"] <= 0:
            st.session_state.at_status = "Insufficient balance"
            return
        signal = _check_signal()
        st.session_state.at_last_check = now
        if signal.get("signal") in ("BUY", "SELL"):
            st.session_state.at_status = f"Signal: {signal['signal']} ({signal.get('confidence', 0)}%)"
            _execute_trade(signal["signal"])
        else:
            st.session_state.at_status = f"Scanning — {signal.get('reason', 'No signal')[:60]}"
    except Exception as exc:
        st.session_state.at_status = f"Loop error: {str(exc)[:60]}"
