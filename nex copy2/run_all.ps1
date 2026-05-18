# Script to start both TMS backend and ML service

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  Starting TMS Services" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# Get script directory
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

# Start ML Service
Write-Host "Starting ML Service on port 8000..." -ForegroundColor Yellow
Start-Process -NoNewWindow -FilePath "python" -ArgumentList "-m uvicorn app:app --host 0.0.0.0 --port 8000" -WorkingDirectory "$scriptDir\ml-service"
Write-Host "[OK] ML Service started" -ForegroundColor Green

# Wait a moment for ML service to start
Start-Sleep -Seconds 2

# Start Backend Service with reload for development
Write-Host "Starting Backend Service on port 3000..." -ForegroundColor Yellow
Start-Process -NoNewWindow -FilePath "python" -ArgumentList "-m uvicorn main:app --host 0.0.0.0 --port 3000 --reload" -WorkingDirectory "$scriptDir\backend-python"
Write-Host "[OK] Backend Service started" -ForegroundColor Green

Write-Host ""
Write-Host "============================================" -ForegroundColor Green
Write-Host "All services are running!" -ForegroundColor Green
Write-Host "Frontend: http://localhost:3000" -ForegroundColor Cyan
Write-Host "API Docs: http://localhost:3000/docs" -ForegroundColor Cyan
Write-Host "ML Service: http://localhost:8000" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Green
Write-Host ""
Write-Host "Press Ctrl+C to exit"
Read-Host "Press Enter to continue"
