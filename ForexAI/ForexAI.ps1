# Skyfall AI Pro v2 - Launch Script
$host.ui.RawUI.WindowTitle = "Skyfall AI Pro v2"

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "  Skyfall AI Pro v2" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

# Check Python
try {
    $pyver = python --version 2>$null
    if (-not $pyver) { $pyver = py --version }
    Write-Host "Python: $pyver" -ForegroundColor Green
} catch {
    Write-Host "Python not found! Install Python 3.10+" -ForegroundColor Red
    exit
}

# Check virtual environment
if (-not (Test-Path ".venv")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv .venv
}

# Activate venv
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& .venv\Scripts\Activate.ps1

# Install dependencies
Write-Host "Installing dependencies..." -ForegroundColor Yellow
pip install -q streamlit plotly pandas numpy python-dotenv Pillow yfinance requests

# Check Ollama
Write-Host ""
Write-Host "Checking Ollama..." -ForegroundColor Yellow
$ollama = Get-Process "ollama" -ErrorAction SilentlyContinue
if ($ollama) {
    Write-Host "Ollama is running" -ForegroundColor Green
} else {
    Write-Host "Ollama not detected. AI features will use simulated data." -ForegroundColor Yellow
    Write-Host "To enable AI: ollama pull tinyllama && ollama serve" -ForegroundColor Gray
}

# Launch
Write-Host ""
Write-Host "Starting Skyfall AI Pro..." -ForegroundColor Cyan
streamlit run main.py