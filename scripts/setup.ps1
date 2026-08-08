# scripts/setup.ps1
# Run this once from the project root: .\scripts\setup.ps1
# Sets up backend venv + deps, frontend deps, and .env files.

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot

Write-Host "== Checking prerequisites ==" -ForegroundColor Cyan
foreach ($cmd in @("python", "node", "npm", "git")) {
    if (-not (Get-Command $cmd -ErrorAction SilentlyContinue)) {
        Write-Host "MISSING: $cmd is not on PATH. See docs/troubleshooting.md" -ForegroundColor Red
        exit 1
    }
}
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
    Write-Host "WARNING: ffmpeg not found. Video rendering will fail until you install it." -ForegroundColor Yellow
    Write-Host "See docs/troubleshooting.md -> 'FFmpeg not found'" -ForegroundColor Yellow
}

Write-Host "== Backend: creating venv ==" -ForegroundColor Cyan
Set-Location "$root\backend"
if (-not (Test-Path ".venv")) {
    python -m venv .venv
}
& ".\.venv\Scripts\Activate.ps1"

Write-Host "== Backend: installing dependencies ==" -ForegroundColor Cyan
pip install --upgrade pip | Out-Null
pip install -r requirements.txt

if (-not (Test-Path ".env")) {
    Copy-Item "..\.env.example" ".env"
    Write-Host "Created backend\.env from .env.example - EDIT IT with your real API keys before running the app." -ForegroundColor Yellow
}

Write-Host "== Frontend: installing dependencies ==" -ForegroundColor Cyan
Set-Location "$root\frontend"
npm install

if (-not (Test-Path ".env.local")) {
    Copy-Item ".env.local.example" ".env.local"
}

Set-Location $root
Write-Host ""
Write-Host "== Setup complete ==" -ForegroundColor Green
Write-Host "Next steps:"
Write-Host "1. Edit backend\.env with your real GEMINI_API_KEY, PEXELS_API_KEY, YOUTUBE_* and JWT_SECRET / ADMIN_PASSWORD"
Write-Host "2. cd backend; .\.venv\Scripts\Activate.ps1; python create_admin.py"
Write-Host "3. Run .\scripts\run.ps1 to start both servers"
