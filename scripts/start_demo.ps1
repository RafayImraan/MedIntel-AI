$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot

Write-Host "Starting MedIntel demo stack..."

if (Get-Command docker -ErrorAction SilentlyContinue) {
  Write-Host "Docker detected. Running docker compose up --build"
  Push-Location $root
  docker compose up --build
  Pop-Location
  exit 0
}

Write-Host "Docker not found. Starting local dev servers with SQLite fallback."

$backendDir = Join-Path $root "backend"
$frontendDir = Join-Path $root "frontend"

Start-Process -FilePath "cmd.exe" -ArgumentList "/c", "set DATABASE_URL=sqlite:///./medintel_live.db&& set DEBUG=false&& .\\.venv\\Scripts\\python -m uvicorn app.main:app --host 127.0.0.1 --port 8000" -WorkingDirectory $backendDir
Start-Process -FilePath "C:\WINDOWS\System32\WindowsPowerShell\v1.0\powershell.exe" -ArgumentList "-Command", "npm run dev -- --host 127.0.0.1 --port 5173" -WorkingDirectory $frontendDir

Write-Host "Backend:  http://127.0.0.1:8000/docs"
Write-Host "Frontend: http://127.0.0.1:5173"
Write-Host "Use Get-NetTCPConnection -LocalPort 8000,5173 to find PIDs to stop"
