"""Skyfall AI Pro v2 — MetaTrader 5 Bridge (Connection Diagnostic Edition)"""

import subprocess
import streamlit as st

_MT5_AVAILABLE = False
_MT5 = None

try:
    import MetaTrader5 as _mt5_mod
    _MT5 = _mt5_mod
    _MT5_AVAILABLE = True
except ImportError:
    pass


# ── Helpers ───────────────────────────────────────────────
def _is_process_running(name):
    """Check if a process is running (Windows)."""
    try:
        out = subprocess.check_output(f'tasklist /FI "IMAGENAME eq {name}"', shell=True, stderr=subprocess.STDOUT)
        return name.encode() in out
    except Exception:
        return False


def _find_terminal():
    """Auto-detect MT5 install path."""
    import os
    candidates = [
        r"C:\Program Files\MetaTrader 5\terminal64.exe",
        r"C:\Program Files (x86)\MetaTrader 5\terminal.exe",
        r"C:\Program Files\MetaTrader5\terminal64.exe",
        r"C:\MetaTrader 5\terminal64.exe",
        r"C:\MetaTrader5\terminal64.exe",
    ]
    for p in candidates:
        if os.path.exists(p):
            return p
    return None


# ── Connection ────────────────────────────────────────────
def mt5_init():
    """Initialize MT5 with detailed diagnostics."""
    if not _MT5_AVAILABLE:
        return False, "MetaTrader5 Python package not installed. Run: `pip install MetaTrader5`"

    # Is MT5 process running?
    if not _is_process_running("terminal64.exe") and not _is_process_running("terminal.exe"):
        return False, "MT5 is **not running**. Please open MetaTrader 5 first."

    # Shutdown any stale connection
    try:
        _MT5.shutdown()
    except Exception:
        pass

    # Try initialize
    ok = _MT5.initialize()
    if not ok:
        path = _find_terminal()
        if path:
            ok = _MT5.initialize(path=path)
        if not ok:
            err = _MT5.last_error() if hasattr(_MT5, "last_error") else "unknown"
            return False, f"MT5 initialize failed ({err}). Try running MT5 as Administrator."

    # Terminal responded — now check login
    ac = _MT5.account_info()
    if ac is None:
        return False, (
            "MT5 is running but **you are not logged in** to a trading account.\n\n"
            "1. Open MetaTrader 5\n"
            "2. Go to **File → Login to Trade Account**\n"
            "3. Enter your broker server, login ID, and password\n"
            "4. Then refresh this page"
        )

    return True, f"Connected to {ac.server} | Account: {ac.login}"


def mt5_status():
    """Quick status check without re-initializing."""
    if not _MT5_AVAILABLE:
        return False, "MT5 package not installed"
    try:
        ac = _MT5.account_info()
        if ac is None:
            return False, "Not logged in"
        return True, f"{ac.server} | {ac.login}"
    except Exception:
        return False, "Connection lost"


# ── Account / Positions ───────────────────────────────────
def get_account():
    if not _MT5_AVAILABLE:
        return _demo_account()
    try:
        a = _MT5.account_info()
        if a is None:
            return _demo_account()
        return {
            "balance": float(a.balance),
            "equity": float(a.equity),
            "margin": float(a.margin),
            "free_margin": float(a.margin_free),
            "margin_level": float(a.margin_level or 0),
            "profit": float(a.profit),
            "profit_pct": (float(a.profit) / float(a.balance) * 100) if a.balance else 0,
            "currency": str(a.currency),
            "login": int(a.login),
            "server": str(a.server),
            "trade_allowed": bool(a.trade_allowed),
        }
    except Exception:
        return _demo_account()


def _demo_account():
    return {
        "balance": 10423.56, "equity": 10456.78, "margin": 1250.0,
        "free_margin": 9206.78, "margin_level": 836.54, "profit": 456.78,
        "profit_pct": 4.57, "currency": "USD", "login": 0,
        "server": "Demo", "trade_allowed": False,
    }


def get_positions():
    if not _MT5_AVAILABLE:
        return _demo_positions()
    try:
        pos = _MT5.positions_get()
        if not pos:
            import pandas as pd
            return pd.DataFrame(columns=["ticket","symbol","type","volume","open_price","current_price","profit","swap"])
        import pandas as pd
        rows = []
        for p in pos:
            rows.append({
                "ticket": int(p.ticket), "symbol": str(p.symbol),
                "type": "BUY" if p.type == 0 else "SELL",
                "volume": float(p.volume), "open_price": float(p.price_open),
                "current_price": float(p.price_current), "profit": float(p.profit),
                "swap": float(p.swap) if hasattr(p, "swap") else 0.0,
            })
        return pd.DataFrame(rows)
    except Exception:
        return _demo_positions()


def _demo_positions():
    import pandas as pd, numpy as np
    np.random.seed(42)
    out = []
    for i, (sym, t) in enumerate(zip(["EURUSD","GBPUSD","USDJPY"], ["BUY","SELL","BUY"])):
        op = round(np.random.uniform(1.08, 1.12), 5)
        cp = round(op + np.random.uniform(-0.005, 0.005), 5)
        profit = round((cp - op) * 0.5 * 100000 * (1 if t == "BUY" else -1), 2)
        out.append({"ticket": 100000+i, "symbol": sym, "type": t, "volume": 0.5,
                    "open_price": op, "current_price": cp, "profit": profit, "swap": 0.0})
    return pd.DataFrame(out)


# ── Order helpers ─────────────────────────────────────────
def _try_order(req):
    """Try the request; if 10030, mutate filling mode and retry."""
    if not _MT5_AVAILABLE:
        return None

    res = _MT5.order_send(req)
    if res and res.retcode != 10030:
        return res

    for mode in (_MT5.ORDER_FILLING_IOC, _MT5.ORDER_FILLING_FOK, _MT5.ORDER_FILLING_RETURN):
        req["type_filling"] = mode
        res = _MT5.order_send(req)
        if res and res.retcode != 10030:
            return res

    req.pop("type_filling", None)
    return _MT5.order_send(req)


def send_order(symbol, side, lots, sl=50, tp=100):
    if not _MT5_AVAILABLE:
        return {"ok": False, "err": "MetaTrader5 not installed"}
    try:
        if not _MT5.symbol_select(symbol, True):
            return {"ok": False, "err": f"Cannot select symbol {symbol}"}

        info = _MT5.symbol_info(symbol)
        tick = _MT5.symbol_info_tick(symbol)
        if tick is None:
            return {"ok": False, "err": f"No tick data for {symbol}"}

        price = tick.ask if side == "BUY" else tick.bid
        point = info.point
        digits = info.digits

        def norm(p):
            return round(p, digits)

        sl_price = norm(price - (sl * point * 10) if side == "BUY" else price + (sl * point * 10))
        tp_price = norm(price + (tp * point * 10) if side == "BUY" else price - (tp * point * 10))
        price = norm(price)

        req = {
            "action": _MT5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": float(lots),
            "type": _MT5.ORDER_TYPE_BUY if side == "BUY" else _MT5.ORDER_TYPE_SELL,
            "price": price,
            "sl": sl_price,
            "tp": tp_price,
            "deviation": 10,
            "magic": 234000,
            "comment": "Skyfall AI",
            "type_time": _MT5.ORDER_TIME_GTC,
            "type_filling": _MT5.ORDER_FILLING_IOC,
        }

        res = _try_order(req)
        if res is None:
            return {"ok": False, "err": "order_send() returned None"}
        if res.retcode == _MT5.TRADE_RETCODE_DONE:
            return {"ok": True, "msg": f"{side} {lots} lot {symbol} @ {res.price}", "ticket": res.order}
        return {"ok": False, "err": f"{res.retcode}: {getattr(res, 'comment', 'no comment')}"}
    except Exception as e:
        return {"ok": False, "err": f"Exception: {str(e)}"}


def close_pos(ticket):
    if not _MT5_AVAILABLE:
        return {"ok": False, "err": "MetaTrader5 not installed"}
    try:
        pos = _MT5.positions_get(ticket=ticket)
        if not pos:
            return {"ok": False, "err": f"Position #{ticket} not found"}
        p = pos[0]
        info = _MT5.symbol_info(p.symbol)
        tick = _MT5.symbol_info_tick(p.symbol)
        if tick is None:
            return {"ok": False, "err": "No tick for closing"}

        close_price = tick.bid if p.type == 0 else tick.ask
        req = {
            "action": _MT5.TRADE_ACTION_DEAL,
            "symbol": p.symbol,
            "volume": p.volume,
            "position": p.ticket,
            "type": _MT5.ORDER_TYPE_SELL if p.type == 0 else _MT5.ORDER_TYPE_BUY,
            "price": round(close_price, info.digits),
            "deviation": 10,
            "magic": 234000,
            "comment": "Skyfall AI Close",
            "type_time": _MT5.ORDER_TIME_GTC,
            "type_filling": _MT5.ORDER_FILLING_IOC,
        }
        res = _try_order(req)
        if res is None:
            return {"ok": False, "err": "Close order returned None"}
        if res.retcode == _MT5.TRADE_RETCODE_DONE:
            return {"ok": True, "msg": f"Closed #{ticket} @ {res.price}"}
        return {"ok": False, "err": f"Close failed: {res.retcode} — {getattr(res, 'comment', 'no comment')}"}
    except Exception as e:
        return {"ok": False, "err": f"Exception: {str(e)}"}


# ── Market data ───────────────────────────────────────────
def get_price(symbol):
    if not _MT5_AVAILABLE:
        return None
    try:
        t = _MT5.symbol_info_tick(symbol)
        if t is None:
            return None
        return {"bid": float(t.bid), "ask": float(t.ask), "time": t.time}
    except Exception:
        return None


def get_ohlc(symbol, tf="M15", bars=200):
    if not _MT5_AVAILABLE:
        return _fallback_ohlc(symbol, tf)
    try:
        tf_map = {
            "M1": _MT5.TIMEFRAME_M1, "M5": _MT5.TIMEFRAME_M5,
            "M15": _MT5.TIMEFRAME_M15, "M30": _MT5.TIMEFRAME_M30,
            "H1": _MT5.TIMEFRAME_H1, "H4": _MT5.TIMEFRAME_H4,
            "D1": _MT5.TIMEFRAME_D1,
        }
        rates = _MT5.copy_rates_from_pos(symbol, tf_map.get(tf, _MT5.TIMEFRAME_M15), 0, bars)
        if rates is None or len(rates) == 0:
            return _fallback_ohlc(symbol, tf)
        import pandas as pd
        df = pd.DataFrame(rates)
        df["timestamp"] = pd.to_datetime(df["time"], unit="s")
        df = df.rename(columns={"tick_volume": "volume"})
        return df[["timestamp", "open", "high", "low", "close", "volume"]]
    except Exception:
        return _fallback_ohlc(symbol, tf)


def _fallback_ohlc(symbol, tf):
    try:
        from data.live_data import get_live_ohlc, symbol_to_yahoo
        return get_live_ohlc(symbol_to_yahoo(symbol), period="5d", interval="15m")
    except Exception:
        from data.market_data import generate_ohlc
        return generate_ohlc(symbol, tf, bars=200)