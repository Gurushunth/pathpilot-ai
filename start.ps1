$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host "=== PathPilot AI - Starting Full Stack ===" -ForegroundColor Cyan

# Ensure backend venv & dependencies
$BackendDir = Join-Path $Root "backend"
$VenvPython = Join-Path $BackendDir ".venv\Scripts\python.exe"
if (-not (Test-Path $VenvPython)) {
    Write-Host "Creating Python virtual environment..."
    python -m venv (Join-Path $BackendDir ".venv")
    & (Join-Path $BackendDir ".venv\Scripts\pip.exe") install -r (Join-Path $BackendDir "requirements.txt")
}

# Train ML model if missing and seed database
Push-Location $BackendDir
if (-not (Test-Path (Join-Path $BackendDir "ml\performance_model.joblib"))) {
    Write-Host "Training ML performance prediction model..."
    & $VenvPython ml\train_model.py
}
Write-Host "Ensuring database is seeded..."
& $VenvPython scripts\seed.py
Pop-Location

# Ensure frontend node_modules
$FrontendDir = Join-Path $Root "frontend"
if (-not (Test-Path (Join-Path $FrontendDir "node_modules"))) {
    Write-Host "Installing frontend dependencies..."
    Push-Location $FrontendDir
    npm install
    Pop-Location
}

Write-Host "Starting FastAPI backend on http://localhost:8000 ..." -ForegroundColor Green
$BackendProc = Start-Process -FilePath $VenvPython -ArgumentList "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000" -WorkingDirectory $BackendDir -PassThru

Write-Host "Starting Next.js frontend on http://localhost:3000 ..." -ForegroundColor Green
$FrontendProc = Start-Process -FilePath "cmd.exe" -ArgumentList "/c", "npm run dev" -WorkingDirectory $FrontendDir -PassThru

Write-Host ""
Write-Host "PathPilot AI is running!" -ForegroundColor Cyan
Write-Host "  Frontend: http://localhost:3000"
Write-Host "  Backend API Docs: http://localhost:8000/docs"
Write-Host "  Demo Student: aarav@pathpilot.edu / student123"
Write-Host "  Demo Admin:   admin@pathpilot.edu / admin123"
Write-Host "Press Ctrl+C or close this window to stop."

try {
    Wait-Process -Id $BackendProc.Id, $FrontendProc.Id
} finally {
    Stop-Process -Id $BackendProc.Id -ErrorAction SilentlyContinue
    Stop-Process -Id $FrontendProc.Id -ErrorAction SilentlyContinue
}
