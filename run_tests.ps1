# Test Runner Script for Enhanced Stock Exchange
# Runs all tests and benchmarks

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Enhanced Stock Exchange - Test Suite" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Set-Location backend

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
.\venv\Scripts\Activate.ps1

# Run unit tests
Write-Host ""
Write-Host "Running Unit Tests..." -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
pytest tests/test_matching.py -v

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Unit tests passed!" -ForegroundColor Green
} else {
    Write-Host "✗ Unit tests failed!" -ForegroundColor Red
}

# Run correctness validation
Write-Host ""
Write-Host "Running Correctness Validation..." -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
python tests/validate_correctness.py

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Correctness validation passed!" -ForegroundColor Green
} else {
    Write-Host "✗ Correctness validation failed!" -ForegroundColor Red
}

# Run benchmarks
Write-Host ""
Write-Host "Running Performance Benchmarks..." -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
python benchmarks/benchmark_throughput.py

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Test Suite Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan

Set-Location ..
