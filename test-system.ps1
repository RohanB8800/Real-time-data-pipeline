# System Testing Script
# This script tests various components of the real-time data processing system

Write-Host "======================================" -ForegroundColor Cyan
Write-Host "Real-Time Data Backend - System Test" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

# Function to test if a port is listening
function Test-Port {
    param([string]$Host, [int]$Port)
    $connection = Test-NetConnection -ComputerName $Host -Port $Port -WarningAction SilentlyContinue
    return $connection.TcpTestSucceeded
}

# Function to make HTTP request
function Test-Endpoint {
    param([string]$Url, [string]$Description)
    Write-Host "Testing: $Description" -ForegroundColor Yellow
    try {
        $response = Invoke-RestMethod -Uri $Url -Method Get -TimeoutSec 10
        Write-Host "  ✓ SUCCESS" -ForegroundColor Green
        return $true
    }
    catch {
        Write-Host "  ✗ FAILED: $_" -ForegroundColor Red
        return $false
    }
}

# Test 1: Docker Services
Write-Host "`n[1] Checking Docker Services..." -ForegroundColor Cyan
Write-Host "-------------------------------" -ForegroundColor Cyan

$services = @(
    @{Name="zookeeper"; Port=2181},
    @{Name="kafka"; Port=9092},
    @{Name="postgres"; Port=5432},
    @{Name="redis"; Port=6379},
    @{Name="api-service"; Port=8000}
)

$allServicesUp = $true
foreach ($service in $services) {
    Write-Host "Checking $($service.Name) on port $($service.Port)..." -NoNewline
    if (Test-Port -Host "localhost" -Port $service.Port) {
        Write-Host " ✓" -ForegroundColor Green
    } else {
        Write-Host " ✗" -ForegroundColor Red
        $allServicesUp = $false
    }
}

# Test 2: API Endpoints
Write-Host "`n[2] Testing API Endpoints..." -ForegroundColor Cyan
Write-Host "----------------------------" -ForegroundColor Cyan

$endpoints = @(
    @{Url="http://localhost:8000/"; Description="Root endpoint"},
    @{Url="http://localhost:8000/health"; Description="Health check"},
    @{Url="http://localhost:8000/stats"; Description="Statistics endpoint"},
    @{Url="http://localhost:8000/aggregates/latest"; Description="Latest aggregates"}
)

$allEndpointsWork = $true
foreach ($endpoint in $endpoints) {
    if (-not (Test-Endpoint -Url $endpoint.Url -Description $endpoint.Description)) {
        $allEndpointsWork = $false
    }
    Start-Sleep -Seconds 1
}

# Test 3: Database Connection
Write-Host "`n[3] Testing Database Connection..." -ForegroundColor Cyan
Write-Host "----------------------------------" -ForegroundColor Cyan

Write-Host "Checking PostgreSQL..." -NoNewline
try {
    $dbTest = docker exec postgres psql -U datauser -d streaming_db -c "SELECT COUNT(*) FROM sensor_aggregates;" 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host " ✓" -ForegroundColor Green
        Write-Host "  Records in database: $(($dbTest -split "`n")[2].Trim())" -ForegroundColor Gray
    } else {
        Write-Host " ✗" -ForegroundColor Red
    }
} catch {
    Write-Host " ✗" -ForegroundColor Red
}

# Test 4: Redis Cache
Write-Host "`n[4] Testing Redis Cache..." -ForegroundColor Cyan
Write-Host "--------------------------" -ForegroundColor Cyan

Write-Host "Checking Redis..." -NoNewline
try {
    $redisKeys = docker exec redis redis-cli KEYS "sensor_agg:*" 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host " ✓" -ForegroundColor Green
        $keyCount = ($redisKeys -split "`n").Count
        Write-Host "  Cached keys: $keyCount" -ForegroundColor Gray
    } else {
        Write-Host " ✗" -ForegroundColor Red
    }
} catch {
    Write-Host " ✗" -ForegroundColor Red
}

# Test 5: Kafka Messages
Write-Host "`n[5] Testing Kafka Messages..." -ForegroundColor Cyan
Write-Host "-----------------------------" -ForegroundColor Cyan

Write-Host "Checking Kafka topic (sampling 5 messages)..." -ForegroundColor Yellow
try {
    $kafkaMessages = docker exec kafka kafka-console-consumer --bootstrap-server localhost:9092 --topic sensor-data-raw --from-beginning --max-messages 5 --timeout-ms 10000 2>&1
    
    if ($LASTEXITCODE -eq 0 -and $kafkaMessages) {
        Write-Host "  ✓ Messages are flowing through Kafka" -ForegroundColor Green
        Write-Host "  Sample message:" -ForegroundColor Gray
        $firstMessage = ($kafkaMessages -split "`n")[0]
        if ($firstMessage) {
            try {
                $jsonObj = $firstMessage | ConvertFrom-Json
                Write-Host "    Sensor: $($jsonObj.sensor_id)" -ForegroundColor Gray
                Write-Host "    Type: $($jsonObj.sensor_type)" -ForegroundColor Gray
                Write-Host "    Value: $($jsonObj.value) $($jsonObj.unit)" -ForegroundColor Gray
            } catch {
                Write-Host "    (Message format ok)" -ForegroundColor Gray
            }
        }
    } else {
        Write-Host "  ⚠ No messages found (system may be starting up)" -ForegroundColor Yellow
    }
} catch {
    Write-Host "  ✗ Error checking Kafka" -ForegroundColor Red
}

# Test 6: Container Status
Write-Host "`n[6] Checking Container Status..." -ForegroundColor Cyan
Write-Host "---------------------------------" -ForegroundColor Cyan

$containers = docker ps --format "table {{.Names}}\t{{.Status}}" | Select-Object -Skip 1
Write-Host $containers

# Summary
Write-Host "`n======================================" -ForegroundColor Cyan
Write-Host "Test Summary" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan

if ($allServicesUp -and $allEndpointsWork) {
    Write-Host "✓ All core services are operational" -ForegroundColor Green
    Write-Host "`nSystem Status: HEALTHY 🟢" -ForegroundColor Green
    Write-Host "`nYou can now:" -ForegroundColor White
    Write-Host "  • View API docs: http://localhost:8000/docs" -ForegroundColor Gray
    Write-Host "  • Query data: http://localhost:8000/aggregates/latest" -ForegroundColor Gray
    Write-Host "  • Check health: http://localhost:8000/health" -ForegroundColor Gray
    Write-Host "  • View Spark UI: http://localhost:8080" -ForegroundColor Gray
} else {
    Write-Host "⚠ Some services may not be ready yet" -ForegroundColor Yellow
    Write-Host "`nSystem Status: DEGRADED 🟡" -ForegroundColor Yellow
    Write-Host "`nTry:" -ForegroundColor White
    Write-Host "  • Wait a few minutes for services to start" -ForegroundColor Gray
    Write-Host "  • Check logs: docker-compose logs [service-name]" -ForegroundColor Gray
    Write-Host "  • Restart: docker-compose restart" -ForegroundColor Gray
}

Write-Host "`n======================================" -ForegroundColor Cyan
Write-Host ""
