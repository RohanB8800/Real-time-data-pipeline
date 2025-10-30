# Real-Time Data Processing Backend

![Architecture](https://img.shields.io/badge/Architecture-Microservices-blue)
![Status](https://img.shields.io/badge/Status-Production--Ready-green)
![Docker](https://img.shields.io/badge/Docker-Compose-blue)
![License](https://img.shields.io/badge/License-Academic-orange)

A production-grade real-time data processing backend built with Apache Kafka, Spark, PostgreSQL, Redis, and FastAPI. Capable of ingesting and processing 8.6+ million sensor readings per day with sub-minute latency.

## 🎯 Project Overview

This system demonstrates a complete real-time data pipeline for IoT sensor data:
- **50 simulated IoT sensors** generating continuous data streams
- **100 messages/second** throughput (scalable to 10,000+)
- **5-minute windowed aggregations** with statistical analysis
- **REST API + WebSocket** delivery for real-time dashboards
- **Complete Infrastructure as Code** for reproducible deployment

## 🏗️ Architecture

```
┌─────────────┐      ┌─────────────┐      ┌─────────────┐      ┌─────────────┐
│   Data      │ ---> │   Kafka     │ ---> │   Spark     │ ---> │ PostgreSQL  │
│ Simulator   │      │   Broker    │      │  Streaming  │      │   + Redis   │
└─────────────┘      └─────────────┘      └─────────────┘      └─────────────┘
                                                                        │
                                                                        v
                                                                 ┌─────────────┐
                                                                 │   FastAPI   │
                                                                 │   Service   │
                                                                 └─────────────┘
```

## 🚀 Quick Start

### Prerequisites
- Docker Desktop 24.0+
- 16GB RAM recommended
- 20GB free disk space

### Start the System

```powershell
# Clone and navigate
git clone <repository-url>
cd Project2

# Create environment configuration
Copy-Item .env.example .env

# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

### Access Services

- **API Documentation**: http://localhost:8000/docs
- **API Health Check**: http://localhost:8000/health
- **Spark UI**: http://localhost:8080
- **Database**: localhost:5432 (user: datauser, db: streaming_db)

### Test the System

```powershell
# Run comprehensive tests
.\test-system.ps1

# Query latest data
curl http://localhost:8000/aggregates/latest

# Get system statistics
curl http://localhost:8000/stats
```

## 📦 Components

| Service | Technology | Purpose |
|---------|-----------|---------|
| **Data Ingestion** | Apache Kafka 7.5 | High-throughput message broker |
| **Stream Processing** | Apache Spark 3.5 | Real-time aggregations |
| **Storage** | PostgreSQL 16 | Durable data persistence |
| **Caching** | Redis 7 | Fast data access |
| **API** | FastAPI | REST + WebSocket delivery |
| **Simulator** | Python 3.11 | IoT data generation |

## 📊 Features

### Real-Time Processing
- ✅ Windowed aggregations (5-min tumbling, 1-hour sliding)
- ✅ Statistical metrics (avg, min, max, count, stddev)
- ✅ Anomaly detection with configurable thresholds
- ✅ Checkpointing for fault tolerance

### Scalability
- ✅ Horizontal scaling at each layer
- ✅ Kafka partitioning for parallelism
- ✅ Spark distributed computing
- ✅ Stateless API for load balancing

### Reliability
- ✅ Kafka message persistence
- ✅ Spark checkpointing
- ✅ Docker health checks
- ✅ Automatic restart policies

### Observability
- ✅ Comprehensive logging
- ✅ Health check endpoints
- ✅ Spark UI for job monitoring
- ✅ API metrics and documentation

## 📁 Project Structure

```
Project2/
├── data-simulator/       # IoT sensor data generator
│   ├── Dockerfile
│   ├── simulator.py
│   └── requirements.txt
├── spark-processor/      # Stream processing service
│   ├── Dockerfile
│   ├── processor.py
│   └── requirements.txt
├── api-service/          # FastAPI REST API
│   ├── Dockerfile
│   ├── main.py
│   └── requirements.txt
├── postgres-init/        # Database initialization
│   └── init.sql
├── docs/                 # Documentation
│   ├── ABSTRACT.md
│   └── REFLECTION.md
├── docker-compose.yml    # Service orchestration
├── .env.example          # Configuration template
├── README.md            # This file
├── QUICKSTART.md        # Detailed setup guide
└── test-system.ps1      # Testing script
```

## 🔧 Configuration

Edit `.env` file to customize:

```env
# Simulator Configuration
SIMULATOR_SENSORS_COUNT=50
SIMULATOR_DATA_RATE=100
SIMULATOR_ANOMALY_RATE=0.05

# Kafka Configuration
KAFKA_TOPIC_RAW=sensor-data-raw
KAFKA_TOPIC_AGGREGATED=sensor-data-aggregated

# Database Configuration
POSTGRES_USER=datauser
POSTGRES_PASSWORD=datapassword123
POSTGRES_DB=streaming_db
```

## 📈 Performance

| Metric | Value |
|--------|-------|
| Throughput | 100-10,000+ msg/sec |
| Latency | <1 minute end-to-end |
| Data Volume | 8.6M+ messages/day |
| Storage | Time-series optimized |
| Query Speed | <100ms (cached) |

## 🛠️ Development

### Make Code Changes

Code is mounted as volumes—changes reflect automatically:

```powershell
# Edit files in your IDE
# Restart affected service
docker-compose restart [service-name]
```

### View Logs

```powershell
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f spark-processor
```

### Database Queries

```powershell
docker exec -it postgres psql -U datauser -d streaming_db

# Example queries
SELECT sensor_type, COUNT(*) FROM sensor_aggregates GROUP BY sensor_type;
SELECT * FROM sensor_aggregates ORDER BY window_start DESC LIMIT 10;
```

## 📚 Documentation

- **[Quick Start Guide](QUICKSTART.md)** - Detailed setup instructions
- **[Architecture Document](README.md)** - Design decisions and justifications
- **[Reflection](docs/REFLECTION.md)** - Project analysis and lessons learned
- **[Abstract](docs/ABSTRACT.md)** - Project summary
- **[API Documentation](http://localhost:8000/docs)** - Interactive API docs (when running)

## 🔒 Security Considerations

**Current (Development)**:
- Network isolation via Docker
- Basic API key authentication
- Environment-based configuration

**Production Recommendations**:
- TLS/SSL encryption
- OAuth2/JWT authentication
- HashiCorp Vault for secrets
- Kafka SASL/ACLs
- Automated backups
- Audit logging

## 🚢 Deployment

### Stop System

```powershell
# Stop containers (keep data)
docker-compose stop

# Stop and remove containers (keep data)
docker-compose down

# Complete cleanup (removes data)
docker-compose down -v
```

### Scale Services

```powershell
# Scale Spark workers
docker-compose up -d --scale spark-worker=3

# Scale API service
docker-compose up -d --scale api-service=2
```

## 🧪 Testing

Run comprehensive system tests:

```powershell
.\test-system.ps1
```

Tests include:
- Service availability checks
- API endpoint testing
- Database connectivity
- Redis cache verification
- Kafka message flow

## 🎓 Learning Outcomes

### Technical Skills
- Stream processing with Apache Spark
- Distributed systems architecture
- Infrastructure as Code (Docker)
- Message-driven architecture
- RESTful API design

### Soft Skills
- Systems thinking and design
- Self-directed learning
- Technical documentation
- Problem-solving
- Project management

## 📝 Future Enhancements

- [ ] Batch processing pipeline (Lambda Architecture)
- [ ] Machine learning integration
- [ ] Advanced monitoring (Prometheus + Grafana)
- [ ] CI/CD pipeline
- [ ] Kubernetes deployment
- [ ] Multi-region support

## 🤝 Contributing

This is an academic project. Feedback and suggestions are welcome!

## 📄 License

Academic Project - IU International University of Applied Sciences

## 👤 Author

**Rohan**  
Data Engineering Project  
October 2025

---

## 🆘 Troubleshooting

### Services won't start
```powershell
# Check Docker is running
docker ps

# Check logs for errors
docker-compose logs

# Restart everything
docker-compose restart
```

### Out of memory
- Increase Docker memory limit in Docker Desktop settings
- Reduce `SIMULATOR_DATA_RATE` in `.env`

### No data in database
- Wait 2-3 minutes for system to initialize
- Check simulator is running: `docker-compose logs data-simulator`
- Verify Kafka has messages: `docker exec kafka kafka-console-consumer --bootstrap-server localhost:9092 --topic sensor-data-raw --max-messages 5`

## 📞 Support

- Check [QUICKSTART.md](QUICKSTART.md) for detailed troubleshooting
- Review logs: `docker-compose logs [service-name]`
- Verify configuration in `.env` file

---

**Built with ❤️ for real-time data processing**
