# scripts/run.ps1
# Run this from the project root: .\scripts\run.ps1
# Starts the backend (uvicorn) and frontend (next dev) in separate windows.

$root = Split-Path -Parent $PSScriptRoot

Write-Host "Starting backend on http://localhost:8000 ..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", `
    "cd '$root\backend'; .\.venv\Scripts\Activate.ps1; uvicorn app.main:app --reload"

Start-Sleep -Seconds 2

Write-Host "Starting frontend on http://localhost:3000 ..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", `
    "cd '$root\frontend'; npm run dev"

Write-Host ""
Write-Host "Two new PowerShell windows were opened (backend + frontend)." -ForegroundColor Green
Write-Host "Frontend:  http://localhost:3000"
Write-Host "Backend:   http://localhost:8000"
Write-Host "Swagger:   http://localhost:8000/docs"
