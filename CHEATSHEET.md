# ⚡ Quick Command Cheat Sheet

Essential commands for daily operations.

---

## 🚀 Start/Stop System

```powershell
# Start everything
docker-compose up -d

# Stop everything
docker-compose down

# Restart all
docker-compose restart

# Restart one service
docker-compose restart api-service
```

---

## 📊 Check Status

```powershell
# Container status
docker-compose ps

# Health check
curl http://localhost:8000/health

# View logs
docker-compose logs -f

# Resource usage
docker stats
```

---

## 📝 View Logs

```powershell
# All logs (live)
docker-compose logs -f

# Specific service
docker-compose logs -f data-simulator
docker-compose logs -f spark-processor
docker-compose logs -f api-service

# Last 50 lines
docker-compose logs --tail=50 kafka
```

---

## 🗄️ Database Queries

```powershell
# Count records
docker exec postgres psql -U datauser -d streaming_db -c "SELECT COUNT(*) FROM sensor_aggregates;"

# Latest records
docker exec postgres psql -U datauser -d streaming_db -c "SELECT * FROM sensor_aggregates ORDER BY window_start DESC LIMIT 10;"

# Redis keys
docker exec redis redis-cli KEYS "sensor_agg:*"
```

---

## 📨 Kafka Operations

```powershell
# List topics
docker exec kafka kafka-topics --bootstrap-server localhost:9092 --list

# View messages (first 10)
docker exec kafka kafka-console-consumer --bootstrap-server localhost:9092 --topic sensor-data-raw --from-beginning --max-messages 10
```

---

## 🔌 API Calls

```powershell
# Health
curl http://localhost:8000/health | ConvertFrom-Json | ConvertTo-Json

# Statistics
curl http://localhost:8000/stats | ConvertFrom-Json | ConvertTo-Json

# Latest data
curl http://localhost:8000/aggregates/latest

# Open docs
start http://localhost:8000/docs
```

---

## 🛠️ Troubleshooting

```powershell
# Rebuild after code changes
docker-compose up -d --build

# Force recreate
docker-compose up -d --force-recreate

# Remove everything and start fresh
docker-compose down -v
docker-compose up -d --build

# Clean Docker
docker system prune -a
```

---

## 💾 Backup

```powershell
# Backup database
docker exec postgres pg_dump -U datauser streaming_db > backup.sql

# Restore database
Get-Content backup.sql | docker exec -i postgres psql -U datauser -d streaming_db
```

---

## 🌐 URLs

- **API Docs**: http://localhost:8000/docs
- **Health**: http://localhost:8000/health
- **Stats**: http://localhost:8000/stats
- **Latest Data**: http://localhost:8000/aggregates/latest
- **Spark UI**: http://localhost:8080

---

## 🔢 Ports

| Service | Port |
|---------|------|
| API | 8000 |
| PostgreSQL | 5432 |
| Redis | 6379 |
| Kafka | 9092 |
| Zookeeper | 2181 |
| Spark Master | 8080 |
| Spark Worker | 8081 |

---

## 📦 Project Structure

```
Project2/
├── api-service/          # REST API
├── data-simulator/       # Data generator
├── spark-processor/      # Stream processor
├── postgres-init/        # DB initialization
├── docker-compose.yml    # Orchestration
├── COMMANDS.md          # Full command reference
└── QUICKSTART.md        # Setup guide
```

---

**For full command reference, see:** [COMMANDS.md](./COMMANDS.md)
