# Enhanced Stock Exchange Setup Script for Windows
# Run this script to set up the entire project

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Enhanced Stock Exchange Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if Docker is installed
Write-Host "Checking Docker installation..." -ForegroundColor Yellow
try {
    $dockerVersion = docker --version
    Write-Host "✓ Docker found: $dockerVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Docker not found. Please install Docker Desktop first." -ForegroundColor Red
    exit 1
}

# Check if Docker Compose is available
Write-Host "Checking Docker Compose..." -ForegroundColor Yellow
try {
    $composeVersion = docker-compose --version
    Write-Host "✓ Docker Compose found: $composeVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Docker Compose not found." -ForegroundColor Red
    exit 1
}

# Check Python
Write-Host "Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "⚠ Python not found in PATH. Backend setup will be skipped." -ForegroundColor Yellow
}

# Check Node.js
Write-Host "Checking Node.js installation..." -ForegroundColor Yellow
try {
    $nodeVersion = node --version
    Write-Host "✓ Node.js found: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "⚠ Node.js not found in PATH. Frontend setup will be skipped." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Setup Options" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "1. Quick Start (Docker - Recommended)"
Write-Host "2. Manual Setup (Backend + Frontend)"
Write-Host "3. Backend Only"
Write-Host "4. Frontend Only"
Write-Host "5. Exit"
Write-Host ""

$choice = Read-Host "Select option (1-5)"

switch ($choice) {
    "1" {
        Write-Host ""
        Write-Host "Starting Docker setup..." -ForegroundColor Cyan
        
        # Create .env files if they don't exist
        if (-not (Test-Path "backend\.env")) {
            Write-Host "Creating backend .env file..." -ForegroundColor Yellow
            Copy-Item "backend\.env.example" "backend\.env"
        }
        
        if (-not (Test-Path "frontend\.env.local")) {
            Write-Host "Creating frontend .env.local file..." -ForegroundColor Yellow
            Copy-Item "frontend\.env.local.example" "frontend\.env.local"
        }
        
        # Start Docker Compose
        Write-Host "Starting services with Docker Compose..." -ForegroundColor Yellow
        docker-compose up -d
        
        Write-Host ""
        Write-Host "✓ Services started successfully!" -ForegroundColor Green
        Write-Host ""
        Write-Host "Access the application at:" -ForegroundColor Cyan
        Write-Host "  Frontend: http://localhost:3000" -ForegroundColor White
        Write-Host "  API:      http://localhost:8000" -ForegroundColor White
        Write-Host "  API Docs: http://localhost:8000/docs" -ForegroundColor White
        Write-Host ""
        Write-Host "To view logs: docker-compose logs -f" -ForegroundColor Yellow
        Write-Host "To stop:      docker-compose down" -ForegroundColor Yellow
    }
    
    "2" {
        Write-Host ""
        Write-Host "Manual setup selected..." -ForegroundColor Cyan
        
        # Backend setup
        Write-Host ""
        Write-Host "Setting up Backend..." -ForegroundColor Yellow
        Set-Location backend
        
        if (-not (Test-Path "venv")) {
            Write-Host "Creating Python virtual environment..." -ForegroundColor Yellow
            python -m venv venv
        }
        
        Write-Host "Activating virtual environment..." -ForegroundColor Yellow
        .\venv\Scripts\Activate.ps1
        
        Write-Host "Installing Python dependencies..." -ForegroundColor Yellow
        pip install -r requirements.txt
        
        if (-not (Test-Path ".env")) {
            Copy-Item ".env.example" ".env"
        }
        
        Set-Location ..
        
        # Start database services
        Write-Host ""
        Write-Host "Starting PostgreSQL and Redis..." -ForegroundColor Yellow
        docker-compose up -d postgres redis
        
        # Frontend setup
        Write-Host ""
        Write-Host "Setting up Frontend..." -ForegroundColor Yellow
        Set-Location frontend
        
        Write-Host "Installing npm dependencies..." -ForegroundColor Yellow
        npm install
        
        if (-not (Test-Path ".env.local")) {
            Copy-Item ".env.local.example" ".env.local"
        }
        
        Set-Location ..
        
        Write-Host ""
        Write-Host "✓ Setup complete!" -ForegroundColor Green
        Write-Host ""
        Write-Host "To start the backend:" -ForegroundColor Cyan
        Write-Host "  cd backend" -ForegroundColor White
        Write-Host "  .\venv\Scripts\Activate.ps1" -ForegroundColor White
        Write-Host "  python main.py" -ForegroundColor White
        Write-Host ""
        Write-Host "To start the frontend:" -ForegroundColor Cyan
        Write-Host "  cd frontend" -ForegroundColor White
        Write-Host "  npm run dev" -ForegroundColor White
    }
    
    "3" {
        Write-Host ""
        Write-Host "Setting up Backend only..." -ForegroundColor Cyan
        Set-Location backend
        
        if (-not (Test-Path "venv")) {
            python -m venv venv
        }
        
        .\venv\Scripts\Activate.ps1
        pip install -r requirements.txt
        
        if (-not (Test-Path ".env")) {
            Copy-Item ".env.example" ".env"
        }
        
        docker-compose up -d postgres redis
        
        Write-Host ""
        Write-Host "✓ Backend setup complete!" -ForegroundColor Green
        Write-Host "Run: python main.py" -ForegroundColor Cyan
    }
    
    "4" {
        Write-Host ""
        Write-Host "Setting up Frontend only..." -ForegroundColor Cyan
        Set-Location frontend
        
        npm install
        
        if (-not (Test-Path ".env.local")) {
            Copy-Item ".env.local.example" ".env.local"
        }
        
        Write-Host ""
        Write-Host "✓ Frontend setup complete!" -ForegroundColor Green
        Write-Host "Run: npm run dev" -ForegroundColor Cyan
    }
    
    "5" {
        Write-Host "Setup cancelled." -ForegroundColor Yellow
        exit 0
    }
    
    default {
        Write-Host "Invalid option." -ForegroundColor Red
        exit 1
    }
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Setup Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
