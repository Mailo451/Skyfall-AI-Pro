from pathlib import Path

# Project root
root = Path(".")

folders = [
    "ai",
    "backtesting",
    "broker",
    "config",
    "dashboard",
    "data/historical",
    "data/live",
    "database",
    "indicators",
    "logs",
    "models",
    "risk",
    "strategies",
    "tests",
    "utils"
]

files = [
    "main.py",
    "requirements.txt",
    "README.md",
    ".env"
]

# Create folders
for folder in folders:
    (root / folder).mkdir(parents=True, exist_ok=True)

# Create files
for file in files:
    (root / file).touch(exist_ok=True)
