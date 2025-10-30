# Project Commands Reference

Complete command reference for the Real-Time Data Processing Backend project.

---

## 📋 Table of Contents

1. [Docker & Docker Compose Commands](#docker--docker-compose-commands)
2. [System Management](#system-management)
3. [Monitoring & Logs](#monitoring--logs)
4. [Database Operations](#database-operations)
5. [Kafka Operations](#kafka-operations)
6. [API Testing](#api-testing)
7. [Troubleshooting](#troubleshooting)
8. [Development Commands](#development-commands)

---

## 🐳 Docker & Docker Compose Commands

### Start the System

```powershell
# Start all services in detached mode
docker-compose up -d

# Start all services with logs visible
docker-compose up

# Start specific service
docker-compose up -d kafka

# Build and start (after code changes)
docker-compose up -d --build

# Force recreate containers
docker-compose up -d --force-recreate
```

### Stop the System

```powershell
# Stop all services (keeps containers)
docker-compose stop

# Stop specific service
docker-compose stop api-service

# Stop and remove containers
docker-compose down

# Stop and remove containers, volumes, and networks
docker-compose down -v

# Stop and remove everything including images
docker-compose down -v --rmi all
```

### Restart Services

```powershell
# Restart all services
docker-compose restart

# Restart specific service
docker-compose restart data-simulator

# Restart multiple services
docker-compose restart kafka spark-processor
```

---

## 🔧 System Management

### Check System Status

```powershell
# List all running containers
docker-compose ps

# Detailed container status
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

# Check Docker resources
docker stats

# Check disk usage
docker system df
```

### Health Checks

```powershell
# API health check
curl http://localhost:8000/health

# Formatted health check
curl http://localhost:8000/health | ConvertFrom-Json | ConvertTo-Json

# Check all service ports
Test-NetConnection -ComputerName localhost -Port 2181  # Zookeeper
Test-NetConnection -ComputerName localhost -Port 9092  # Kafka
Test-NetConnection -ComputerName localhost -Port 5432  # PostgreSQL
Test-NetConnection -ComputerName localhost -Port 6379  # Redis
Test-NetConnection -ComputerName localhost -Port 8000  # API
Test-NetConnection -ComputerName localhost -Port 8080  # Spark UI
```

### Container Management

```powershell
# Execute command in container
docker exec -it <container-name> bash

# Execute command as specific user
docker exec -it --user root postgres bash

# Copy files from container
docker cp postgres:/var/lib/postgresql/data/backup.sql ./backup.sql

# Copy files to container
docker cp ./config.yml api-service:/app/config.yml
```

---

## 📊 Monitoring & Logs

### View Logs

```powershell
# All services logs (real-time)
docker-compose logs -f

# Specific service logs
docker-compose logs -f data-simulator
docker-compose logs -f spark-processor
docker-compose logs -f api-service

# Last N lines of logs
docker-compose logs --tail=50 kafka
docker-compose logs --tail=100 postgres

# Logs since timestamp
docker-compose logs --since="2025-10-23T14:00:00"

# Logs for specific time range
docker-compose logs --since="1h" api-service
```

### Search Logs

```powershell
# Search for errors
docker-compose logs | Select-String "error" -CaseSensitive

# Search in specific service
docker-compose logs data-simulator | Select-String "Sent.*messages"

# Search Spark logs for batch processing
docker-compose logs spark-processor | Select-String "Writing batch"

# Search API logs for requests
docker-compose logs api-service | Select-String "GET|POST"
```

### Performance Monitoring

```powershell
# Real-time stats for all containers
docker stats

# Stats for specific container
docker stats data-simulator

# One-time stats (no streaming)
docker stats --no-stream
```

---

## 🗄️ Database Operations

### PostgreSQL Commands

```powershell
# Connect to PostgreSQL
docker exec -it postgres psql -U datauser -d streaming_db

# Run SQL query from command line
docker exec postgres psql -U datauser -d streaming_db -c "SELECT COUNT(*) FROM sensor_aggregates;"

# Get table information
docker exec postgres psql -U datauser -d streaming_db -c "\dt"

# Describe table schema
docker exec postgres psql -U datauser -d streaming_db -c "\d sensor_aggregates"

# Export data to CSV
docker exec postgres psql -U datauser -d streaming_db -c "COPY sensor_aggregates TO '/tmp/export.csv' CSV HEADER;"

# Backup database
docker exec postgres pg_dump -U datauser streaming_db > backup.sql

# Restore database
cat backup.sql | docker exec -i postgres psql -U datauser -d streaming_db
```

### PostgreSQL Queries

```powershell
# Count total records
docker exec postgres psql -U datauser -d streaming_db -c "SELECT COUNT(*) FROM sensor_aggregates;"

# Latest records
docker exec postgres psql -U datauser -d streaming_db -c "SELECT * FROM sensor_aggregates ORDER BY window_start DESC LIMIT 10;"

# Records by sensor type
docker exec postgres psql -U datauser -d streaming_db -c "SELECT sensor_type, COUNT(*) FROM sensor_aggregates GROUP BY sensor_type;"

# Records by location
docker exec postgres psql -U datauser -d streaming_db -c "SELECT location, COUNT(*) FROM sensor_aggregates GROUP BY location;"

# Time range
docker exec postgres psql -U datauser -d streaming_db -c "SELECT MIN(window_start), MAX(window_start) FROM sensor_aggregates;"

# Average values by sensor type
docker exec postgres psql -U datauser -d streaming_db -c "SELECT sensor_type, AVG(avg_value) FROM sensor_aggregates GROUP BY sensor_type;"
```

### Redis Commands

```powershell
# Connect to Redis CLI
docker exec -it redis redis-cli

# Get all keys
docker exec redis redis-cli KEYS "*"

# Get sensor aggregate keys
docker exec redis redis-cli KEYS "sensor_agg:*"

# Count keys
docker exec redis redis-cli DBSIZE

# Get specific key value
docker exec redis redis-cli GET "sensor_agg:temperature:Factory"

# Delete all keys (use with caution!)
docker exec redis redis-cli FLUSHALL

# Get Redis info
docker exec redis redis-cli INFO

# Monitor Redis commands in real-time
docker exec redis redis-cli MONITOR
```

---

## 📨 Kafka Operations

### Kafka Topics

```powershell
# List all topics
docker exec kafka kafka-topics --bootstrap-server localhost:9092 --list

# Describe topic
docker exec kafka kafka-topics --bootstrap-server localhost:9092 --describe --topic sensor-data-raw

# Create new topic
docker exec kafka kafka-topics --bootstrap-server localhost:9092 --create --topic new-topic --partitions 3 --replication-factor 1

# Delete topic
docker exec kafka kafka-topics --bootstrap-server localhost:9092 --delete --topic sensor-data-raw
```

### Kafka Messages

```powershell
# Consume messages from beginning
docker exec kafka kafka-console-consumer --bootstrap-server localhost:9092 --topic sensor-data-raw --from-beginning --max-messages 10

# Consume latest messages
docker exec kafka kafka-console-consumer --bootstrap-server localhost:9092 --topic sensor-data-raw

# Consume with timeout
docker exec kafka kafka-console-consumer --bootstrap-server localhost:9092 --topic sensor-data-raw --from-beginning --max-messages 5 --timeout-ms 10000

# Produce test message
docker exec -it kafka kafka-console-producer --bootstrap-server localhost:9092 --topic sensor-data-raw
# Then type your JSON message and press Ctrl+D
```

### Kafka Consumer Groups

```powershell
# List consumer groups
docker exec kafka kafka-consumer-groups --bootstrap-server localhost:9092 --list

# Describe consumer group
docker exec kafka kafka-consumer-groups --bootstrap-server localhost:9092 --describe --group spark-streaming-consumer

# Reset consumer group offset
docker exec kafka kafka-consumer-groups --bootstrap-server localhost:9092 --group spark-streaming-consumer --reset-offsets --to-earliest --topic sensor-data-raw --execute
```

---

## 🔌 API Testing

### Basic API Calls

```powershell
# Root endpoint
curl http://localhost:8000/

# Health check
curl http://localhost:8000/health

# Statistics
curl http://localhost:8000/stats

# API documentation (opens in browser)
start http://localhost:8000/docs
```

### Formatted API Responses

```powershell
# Health check (formatted)
curl http://localhost:8000/health | ConvertFrom-Json | ConvertTo-Json

# Statistics (formatted)
curl http://localhost:8000/stats | ConvertFrom-Json | ConvertTo-Json -Depth 5

# Latest aggregates (formatted)
curl http://localhost:8000/aggregates/latest | ConvertFrom-Json | ConvertTo-Json -Depth 5
```

### Query Aggregates

```powershell
# Get latest aggregates
curl http://localhost:8000/aggregates/latest

# Get aggregates from last 24 hours (default)
curl http://localhost:8000/aggregates

# Get aggregates with filters
curl "http://localhost:8000/aggregates?sensor_type=temperature&hours=12&limit=50"

# Get aggregates by location
curl "http://localhost:8000/aggregates?location=Factory"

# Get aggregates by sensor type
curl "http://localhost:8000/aggregates?sensor_type=energy"

# Get Redis cached data
curl http://localhost:8000/aggregates/redis
```

### Advanced API Testing

```powershell
# Save response to file
curl http://localhost:8000/aggregates/latest -o aggregates.json

# Test with specific headers
curl -H "X-API-Key: your-secret-api-key" http://localhost:8000/aggregates/latest

# POST request (if needed)
curl -X POST -H "Content-Type: application/json" -d '{"key":"value"}' http://localhost:8000/endpoint

# Measure response time
Measure-Command { curl http://localhost:8000/aggregates/latest }
```

---

## 🛠️ Troubleshooting

### Container Issues

```powershell
# Check why container failed
docker-compose logs <service-name>

# Inspect container
docker inspect <container-name>

# Check container processes
docker top <container-name>

# Remove stopped containers
docker container prune

# Remove all unused resources
docker system prune -a
```

### Network Issues

```powershell
# List Docker networks
docker network ls

# Inspect project network
docker network inspect project2_streaming-network

# Test connectivity between containers
docker exec data-simulator ping kafka

# Check DNS resolution
docker exec data-simulator nslookup kafka
```

### Volume Issues

```powershell
# List volumes
docker volume ls

# Inspect volume
docker volume inspect project2_postgres-data

# Remove unused volumes
docker volume prune

# Remove specific volume
docker volume rm project2_postgres-data
```

### Service-Specific Troubleshooting

```powershell
# Check Kafka broker status
docker exec kafka kafka-broker-api-versions --bootstrap-server localhost:9092

# Test PostgreSQL connection
docker exec postgres pg_isready -U datauser

# Test Redis connection
docker exec redis redis-cli ping

# Check Spark Master UI
start http://localhost:8080

# Check Spark Worker
docker exec spark-worker curl localhost:8081
```

---

## 💻 Development Commands

### Code Changes

```powershell
# Rebuild specific service after code changes
docker-compose build data-simulator
docker-compose up -d data-simulator

# Rebuild and restart all services
docker-compose up -d --build

# Build without cache
docker-compose build --no-cache
```

### Testing

```powershell
# Run test script
.\test-system.ps1

# Quick health check
curl http://localhost:8000/health

# Check data flow
docker logs data-simulator --tail 5 | Select-String "Sent"
docker logs spark-processor --tail 5 | Select-String "Writing batch"
```

### Configuration Changes

```powershell
# Edit environment variables
notepad .env

# Apply changes (restart required)
docker-compose down
docker-compose up -d

# Check current configuration
docker-compose config
```

### Git Operations

```powershell
# Initialize repository
git init
git add .
git commit -m "Initial commit"

# Create branch for development
git checkout -b development

# View status
git status

# View changes
git diff

# Commit changes
git add .
git commit -m "Description of changes"

# View commit history
git log --oneline --graph
```

---

## 📊 Performance Testing

### Load Testing

```powershell
# Check data simulator rate
docker logs data-simulator | Select-String "Rate:"

# Monitor database growth
while ($true) {
    docker exec postgres psql -U datauser -d streaming_db -c "SELECT COUNT(*) FROM sensor_aggregates;"
    Start-Sleep -Seconds 10
}

# Monitor Kafka lag
docker exec kafka kafka-consumer-groups --bootstrap-server localhost:9092 --describe --group spark-streaming-consumer
```

### Resource Usage

```powershell
# Monitor CPU and memory
docker stats --no-stream

# Check container resource limits
docker inspect <container-name> | Select-String -Pattern "Memory|Cpu"

# Disk usage by service
docker system df -v
```

---

## 🔄 Maintenance Commands

### Cleanup

```powershell
# Remove stopped containers
docker-compose rm

# Remove volumes (data will be lost!)
docker-compose down -v

# Clean up Docker system
docker system prune -a --volumes

# Remove old images
docker image prune -a
```

### Backup

```powershell
# Backup database
docker exec postgres pg_dump -U datauser streaming_db > backup_$(Get-Date -Format 'yyyyMMdd_HHmmss').sql

# Backup Redis data
docker exec redis redis-cli SAVE
docker cp redis:/data/dump.rdb ./redis_backup_$(Get-Date -Format 'yyyyMMdd_HHmmss').rdb

# Export Docker volumes
docker run --rm -v project2_postgres-data:/data -v ${PWD}:/backup alpine tar czf /backup/postgres-backup.tar.gz /data
```

### Restore

```powershell
# Restore database
Get-Content backup.sql | docker exec -i postgres psql -U datauser -d streaming_db

# Restore Redis data
docker cp redis_backup.rdb redis:/data/dump.rdb
docker-compose restart redis
```

---

## 📝 Quick Reference Commands

### Start/Stop

```powershell
docker-compose up -d              # Start all services
docker-compose down               # Stop all services
docker-compose restart            # Restart all services
```

### Monitoring

```powershell
docker-compose ps                 # Service status
docker-compose logs -f            # Follow all logs
docker stats                      # Resource usage
curl http://localhost:8000/health # API health
```

### Database

```powershell
docker exec postgres psql -U datauser -d streaming_db -c "SELECT COUNT(*) FROM sensor_aggregates;"
docker exec redis redis-cli KEYS "sensor_agg:*"
```

### Kafka

```powershell
docker exec kafka kafka-topics --bootstrap-server localhost:9092 --list
docker exec kafka kafka-console-consumer --bootstrap-server localhost:9092 --topic sensor-data-raw --from-beginning --max-messages 5
```

---

## 🌐 Useful URLs

- **API Documentation**: http://localhost:8000/docs
- **API Health**: http://localhost:8000/health
- **API Stats**: http://localhost:8000/stats
- **Latest Data**: http://localhost:8000/aggregates/latest
- **Spark Master UI**: http://localhost:8080
- **Spark Worker UI**: http://localhost:8081

---

## 🔐 Default Credentials

| Service | Username | Password | Database/Info |
|---------|----------|----------|---------------|
| PostgreSQL | datauser | datapassword123 | streaming_db |
| Redis | - | (no password) | - |
| Kafka | - | (no auth) | - |
| API | - | X-API-Key header | your-secret-api-key |

---

## 🆘 Emergency Commands

```powershell
# System not responding - force stop all
docker-compose kill
docker-compose down -v

# Start fresh
docker-compose down -v
docker-compose up -d --build

# Check what's eating resources
docker stats --no-stream --format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}"

# Free up disk space
docker system prune -a --volumes -f
```

---

**Last Updated:** October 23, 2025  
**Project:** Real-Time Data Processing Backend  
**Version:** 1.0.0
