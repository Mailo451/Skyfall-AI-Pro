"""Setup script for Skyfall AI Pro"""
import os
import sys

def create_env():
    """Create .env file if it doesn't exist."""
    if not os.path.exists(".env"):
        with open(".env", "w") as f:
            f.write("""# Skyfall AI Pro v2 - Environment Variables
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=tinyllama

# Broker Connection (MetaTrader 5)
BROKER_SERVER=
BROKER_LOGIN=
BROKER_PASSWORD=
""")
        print("Created .env file")
    else:
        print(".env already exists")

def check_dependencies():
    """Check if required packages are installed."""
    required = ["streamlit", "plotly", "pandas", "numpy", "requests"]
    missing = []
    
    for pkg in required:
        try:
            __import__(pkg)
        except ImportError:
            missing.append(pkg)
    
    if missing:
        print(f"Missing packages: {', '.join(missing)}")
        print("Install with: pip install " + " ".join(missing))
    else:
        print("All core dependencies installed")

if __name__ == "__main__":
    print("Skyfall AI Pro v2 - Setup")
    print("-" * 40)
    create_env()
    check_dependencies()
    print("Done!")