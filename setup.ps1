# Project Setup Script
# Automates the complete setup of the Real-Time Data Processing Backend

param(
    [switch]$CleanStart,
    [switch]$SkipBuild
)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Real-Time Data Backend - Setup Script" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Step 1: Check Prerequisites
Write-Host "[1/6] Checking Prerequisites..." -ForegroundColor Yellow
Write-Host "----------------------------" -ForegroundColor Yellow

# Check Docker
try {
    $dockerVersion = docker --version
    Write-Host "✓ Docker found: $dockerVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Docker not found! Please install Docker Desktop" -ForegroundColor Red
    exit 1
}

# Check Docker Compose
try {
    $composeVersion = docker-compose --version
    Write-Host "✓ Docker Compose found: $composeVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Docker Compose not found!" -ForegroundColor Red
    exit 1
}

# Check if Docker is running
try {
    docker ps | Out-Null
    Write-Host "✓ Docker daemon is running" -ForegroundColor Green
} catch {
    Write-Host "✗ Docker daemon is not running! Please start Docker Desktop" -ForegroundColor Red
    exit 1
}

# Step 2: Clean Previous Installation (if requested)
if ($CleanStart) {
    Write-Host "`n[2/6] Cleaning Previous Installation..." -ForegroundColor Yellow
    Write-Host "---------------------------------------" -ForegroundColor Yellow
    
    Write-Host "Stopping and removing containers..." -NoNewline
    docker-compose down -v 2>&1 | Out-Null
    Write-Host " ✓" -ForegroundColor Green
    
    Write-Host "Cleaning up Docker resources..." -NoNewline
    docker system prune -f 2>&1 | Out-Null
    Write-Host " ✓" -ForegroundColor Green
} else {
    Write-Host "`n[2/6] Skipping Clean (use -CleanStart to clean)" -ForegroundColor Gray
}

# Step 3: Create Environment File
Write-Host "`n[3/6] Setting Up Environment..." -ForegroundColor Yellow
Write-Host "------------------------------" -ForegroundColor Yellow

if (-not (Test-Path ".env")) {
    Write-Host "Creating .env file from template..." -NoNewline
    Copy-Item ".env.example" ".env" -Force
    Write-Host " ✓" -ForegroundColor Green
} else {
    Write-Host "✓ .env file already exists" -ForegroundColor Green
}

# Step 4: Build Docker Images
if (-not $SkipBuild) {
    Write-Host "`n[4/6] Building Docker Images..." -ForegroundColor Yellow
    Write-Host "------------------------------" -ForegroundColor Yellow
    
    Write-Host "This may take several minutes on first run..." -ForegroundColor Gray
    docker-compose build
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ Images built successfully" -ForegroundColor Green
    } else {
        Write-Host "✗ Build failed!" -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host "`n[4/6] Skipping Build (use without -SkipBuild to build)" -ForegroundColor Gray
}

# Step 5: Start Services
Write-Host "`n[5/6] Starting Services..." -ForegroundColor Yellow
Write-Host "-------------------------" -ForegroundColor Yellow

Write-Host "Starting all containers..." -ForegroundColor Gray
docker-compose up -d

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ All services started" -ForegroundColor Green
} else {
    Write-Host "✗ Failed to start services!" -ForegroundColor Red
    exit 1
}

# Step 6: Wait for Services to Initialize
Write-Host "`n[6/6] Waiting for Services to Initialize..." -ForegroundColor Yellow
Write-Host "------------------------------------------" -ForegroundColor Yellow

Write-Host "Waiting for services to be ready (this may take 30-60 seconds)..." -ForegroundColor Gray

$maxAttempts = 30
$attempt = 0
$allReady = $false

while ($attempt -lt $maxAttempts -and -not $allReady) {
    Start-Sleep -Seconds 2
    $attempt++
    
    try {
        # Check if API is responding
        $response = Invoke-RestMethod -Uri "http://localhost:8000/health" -Method Get -TimeoutSec 2 -ErrorAction Stop
        
        if ($response.status -eq "healthy") {
            $allReady = $true
            Write-Host "✓ Services are ready!" -ForegroundColor Green
        } else {
            Write-Host "." -NoNewline -ForegroundColor Gray
        }
    } catch {
        Write-Host "." -NoNewline -ForegroundColor Gray
    }
}

Write-Host ""

if (-not $allReady) {
    Write-Host "⚠ Services are still initializing. Please wait a few more minutes." -ForegroundColor Yellow
    Write-Host "  You can check status with: docker-compose ps" -ForegroundColor Gray
}

# Summary
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Setup Complete!" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

Write-Host "`nSystem Status:" -ForegroundColor White
docker-compose ps

Write-Host "`nQuick Access:" -ForegroundColor White
Write-Host "  • API Documentation: http://localhost:8000/docs" -ForegroundColor Gray
Write-Host "  • API Health Check: http://localhost:8000/health" -ForegroundColor Gray
Write-Host "  • Latest Data: http://localhost:8000/aggregates/latest" -ForegroundColor Gray
Write-Host "  • Spark UI: http://localhost:8080" -ForegroundColor Gray

Write-Host "`nUseful Commands:" -ForegroundColor White
Write-Host "  • View logs: docker-compose logs -f" -ForegroundColor Gray
Write-Host "  • Stop system: docker-compose down" -ForegroundColor Gray
Write-Host "  • Restart: docker-compose restart" -ForegroundColor Gray
Write-Host "  • Run tests: .\test-system.ps1" -ForegroundColor Gray

Write-Host "`nFor full command reference, see: COMMANDS.md" -ForegroundColor White
Write-Host "For quick reference, see: CHEATSHEET.md" -ForegroundColor White

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host ""

# Test API if ready
if ($allReady) {
    Write-Host "Quick Test:" -ForegroundColor Yellow
    Write-Host "-----------" -ForegroundColor Yellow
    
    try {
        $stats = Invoke-RestMethod -Uri "http://localhost:8000/stats" -Method Get
        Write-Host "✓ Total Records: $($stats.total_records)" -ForegroundColor Green
        Write-Host "✓ Sensor Types: $($stats.sensor_types -join ', ')" -ForegroundColor Green
        Write-Host "✓ Locations: $($stats.locations -join ', ')" -ForegroundColor Green
    } catch {
        Write-Host "⚠ Could not fetch stats (system may still be initializing)" -ForegroundColor Yellow
    }
}

Write-Host "`nSetup completed successfully! 🎉" -ForegroundColor Green
Write-Host ""
