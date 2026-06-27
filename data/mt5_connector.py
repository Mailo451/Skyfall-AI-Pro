import os
from dotenv import load_dotenv
import MetaTrader5 as mt5

# Load .env
load_dotenv()

login = os.getenv("MT5_LOGIN")
password = os.getenv("MT5_PASSWORD")
server = os.getenv("MT5_SERVER")

print("Initializing MetaTrader 5...")

if not mt5.initialize():
    print("❌ Failed to initialize MT5")
    print("Error:", mt5.last_error())
    quit()

print("✅ MT5 initialized")

authorized = mt5.login(
    login=int(login),
    password=password,
    server=server
)

import os
from dotenv import load_dotenv
import MetaTrader5 as mt5

# Load .env
load_dotenv()

login = os.getenv("MT5_LOGIN")
password = os.getenv("MT5_PASSWORD")
server = os.getenv("MT5_SERVER")

print("Initializing MetaTrader 5...")

if not mt5.initialize():
    print("❌ Failed to initialize MT5")
    print("Error:", mt5.last_error())
    quit()

print("✅ MT5 initialized")

authorized = mt5.login(
    login=int(login),
    password=password,
    server=server
)

if not authorized:
    print("❌ Login failed")
    print("Error:", mt5.last_error())
    mt5.shutdown()
    quit()

account = mt5.account_info()

print("\n===== ACCOUNT INFO =====")
print("Login:", account.login)
print("Server:", account.server)
print("Balance:", account.balance)
print("Equity:", account.equity)

mt5.shutdown()