# Quick Start Guide

## Prerequisites

Before starting, ensure you have:

- **Docker Desktop** 24.0+ installed and running
- **Docker Compose** 2.20+ installed
- **Git** 2.40+ for version control
- At least **16GB RAM** (8GB minimum, but performance may be affected)
- At least **20GB free disk space**

## Installation Steps

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd Project2
```

### 2. Create Environment Configuration

Copy the example environment file and customize if needed:

```bash
# On Windows PowerShell:
Copy-Item .env.example .env

# Or on Linux/Mac:
cp .env.example .env
```

Edit `.env` file if you want to change default configurations (optional).

### 3. Build and Start All Services

Start all services using Docker Compose:

```bash
docker-compose up -d
```

This will:
- Download required Docker images
- Build custom images for simulator, processor, and API
- Start all services in the background
- Set up networks and volumes

**Note**: First-time setup may take 10-15 minutes depending on your internet connection.

### 4. Verify Services are Running

Check the status of all services:

```bash
docker-compose ps
```

All services should show "Up" status.

### 5. View Logs

To monitor what's happening:

```bash
# View all logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f data-simulator
docker-compose logs -f spark-processor
docker-compose logs -f api-service
```

Press `Ctrl+C` to stop viewing logs.

## Accessing Services

Once all services are running:

### API Documentation (Swagger UI)
- URL: http://localhost:8000/docs
- Interactive API documentation
- Test endpoints directly from browser

### API Endpoints
- Health Check: http://localhost:8000/health
- Statistics: http://localhost:8000/stats
- Latest Data: http://localhost:8000/aggregates/latest
- All Aggregates: http://localhost:8000/aggregates

### Spark UI
- URL: http://localhost:8080
- Monitor Spark jobs and cluster status

### PostgreSQL Database
- Host: localhost
- Port: 5432
- Database: streaming_db
- Username: datauser
- Password: datapassword123

Connect using any PostgreSQL client (pgAdmin, DBeaver, psql):

```bash
# Using psql
psql -h localhost -p 5432 -U datauser -d streaming_db
```

### Redis Cache
- Host: localhost
- Port: 6379

Connect using redis-cli:

```bash
docker exec -it redis redis-cli
```

## Testing the System

### 1. Check if Data is Flowing

Check Kafka messages:

```bash
docker exec -it kafka kafka-console-consumer --bootstrap-server localhost:9092 --topic sensor-data-raw --from-beginning --max-messages 10
```

### 2. Query the API

```bash
# Get health status
curl http://localhost:8000/health

# Get statistics
curl http://localhost:8000/stats

# Get latest aggregates
curl http://localhost:8000/aggregates/latest

# Get aggregates for specific sensor type
curl "http://localhost:8000/aggregates?sensor_type=temperature&limit=10"
```

### 3. Check Database

```bash
docker exec -it postgres psql -U datauser -d streaming_db -c "SELECT COUNT(*) FROM sensor_aggregates;"
```

### 4. Check Redis Cache

```bash
docker exec -it redis redis-cli KEYS "sensor_agg:*"
```

## Common Issues and Solutions

### Issue: Services fail to start

**Solution**: Check if ports are already in use:
```bash
# Check port usage
netstat -ano | findstr "8000 5432 6379 9092"

# Stop conflicting services or change ports in docker-compose.yml
```

### Issue: Out of memory errors

**Solution**: Increase Docker memory allocation:
- Open Docker Desktop
- Go to Settings > Resources
- Increase memory to at least 8GB
- Click "Apply & Restart"

### Issue: Kafka connection errors

**Solution**: Wait for Kafka to fully start (can take 30-60 seconds):
```bash
# Check Kafka health
docker-compose logs kafka | grep "started (kafka.server.KafkaServer)"
```

### Issue: No data in database

**Solution**: 
1. Check if data simulator is running: `docker-compose logs data-simulator`
2. Check if Spark processor is running: `docker-compose logs spark-processor`
3. Verify Kafka has messages: See "Check if Data is Flowing" above

## Stopping the System

### Stop all services (keeps data):
```bash
docker-compose stop
```

### Stop and remove containers (keeps data in volumes):
```bash
docker-compose down
```

### Complete cleanup (removes all data):
```bash
docker-compose down -v
```

## Restarting Services

### Restart all services:
```bash
docker-compose restart
```

### Restart specific service:
```bash
docker-compose restart spark-processor
```

### Rebuild and restart after code changes:
```bash
docker-compose up -d --build
```

## Development Mode

### Make code changes without rebuilding

All application code is mounted as volumes, so changes are reflected automatically:

- `data-simulator/`: Restart simulator to see changes
- `spark-processor/`: Restart processor to see changes
- `api-service/`: Changes auto-reload (FastAPI hot reload enabled)

### Restart specific service after changes:
```bash
docker-compose restart data-simulator
```

## Monitoring

### View resource usage:
```bash
docker stats
```

### Check service health:
```bash
docker-compose ps
curl http://localhost:8000/health
```

## Next Steps

1. **Explore the API**: Visit http://localhost:8000/docs
2. **Query Data**: Use the provided endpoints to fetch aggregated data
3. **Customize**: Modify simulator parameters in `.env` file
4. **Scale**: Increase `SIMULATOR_DATA_RATE` to generate more data
5. **Analyze**: Connect to PostgreSQL and run custom queries

## Getting Help

- Check logs: `docker-compose logs [service-name]`
- Restart services: `docker-compose restart [service-name]`
- Review documentation in `docs/` folder
- Check GitHub issues (if applicable)

## Production Deployment

For production deployment:

1. Change default passwords in `.env`
2. Enable TLS/SSL for all services
3. Set up proper authentication
4. Configure monitoring and alerting
5. Set up automated backups
6. Use managed services for production (AWS, Azure, GCP)
7. Implement proper security groups and network policies

---

**Ready to build amazing real-time data applications!** 🚀
