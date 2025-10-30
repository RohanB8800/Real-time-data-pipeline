# Real-Time Data Processing Backend

## Project Overview
A scalable, reliable real-time data processing system built with microservices architecture for handling massive streaming data volumes (1M+ data points). The system continuously ingests, processes, and aggregates data for real-time reporting applications.

## Architecture Overview

### System Components

#### 1. **Data Ingestion Layer**
- **Apache Kafka**: Message broker for reliable, scalable data streaming
- **Zookeeper**: Kafka cluster coordination
- Features: High throughput, fault tolerance, message persistence

#### 2. **Data Processing Layer**
- **Apache Spark Streaming**: Real-time data processing and aggregation
- Features: Windowing functions, stateful processing, micro-batch processing

#### 3. **Data Storage Layer**
- **PostgreSQL**: Aggregated data storage
- **Redis**: Real-time caching and fast data access
- Features: ACID compliance, high-speed in-memory storage

#### 4. **API/Delivery Layer**
- **FastAPI**: RESTful API for data delivery
- **WebSocket**: Real-time data streaming to clients
- Features: High performance, async support, auto-documentation

#### 5. **Data Generation Layer**
- **Python Data Simulator**: Simulates real-time sensor/IoT data streams
- Features: Configurable data rate, realistic time-series patterns

### Technology Stack
- **Containerization**: Docker & Docker Compose
- **Message Broker**: Apache Kafka 3.6
- **Stream Processing**: Apache Spark 3.5
- **Databases**: PostgreSQL 16, Redis 7
- **API Framework**: FastAPI (Python 3.11)
- **Data Generation**: Python with Pandas, NumPy

## Key Design Decisions

### 1. Microservices Architecture
**Why?**: Isolation, independent scaling, fault tolerance, easier maintenance

### 2. Apache Kafka for Data Ingestion
**Justification**:
- High throughput (millions of messages/sec)
- Distributed, fault-tolerant architecture
- Message persistence for replay capability
- Strong ecosystem and community support
- Pull-based consumption model for backpressure handling

### 3. Apache Spark for Data Processing
**Justification**:
- Native support for stream processing (Structured Streaming)
- Advanced windowing and aggregation functions
- Scalability through distributed computing
- Integration with Kafka
- Support for stateful operations

### 4. PostgreSQL + Redis Combination
**Justification**:
- PostgreSQL: Reliable storage for aggregated data with ACID guarantees
- Redis: Ultra-fast caching for real-time queries
- Best of both worlds: durability and speed

### 5. FastAPI for Data Delivery
**Justification**:
- High performance (comparable to Node.js)
- Built-in async support
- Auto-generated API documentation
- WebSocket support for real-time streaming
- Type safety with Pydantic

## Reliability, Scalability & Maintainability

### Reliability Strategies
1. **Message Durability**: Kafka replication factor and persistence
2. **Checkpoint Recovery**: Spark checkpointing for fault recovery
3. **Health Monitoring**: Docker health checks for all services
4. **Data Validation**: Schema validation at ingestion
5. **Error Handling**: Dead letter queues for failed messages

### Scalability Strategies
1. **Horizontal Scaling**: Kafka partitions, Spark executors
2. **Load Balancing**: Multiple consumer instances
3. **Caching**: Redis for frequently accessed data
4. **Stateless Services**: API layer designed for horizontal scaling
5. **Resource Management**: Docker resource limits and reservations

### Maintainability Strategies
1. **Infrastructure as Code**: Docker Compose for reproducibility
2. **Version Control**: Git for all configurations and code
3. **Modular Design**: Clear separation of concerns
4. **Documentation**: Comprehensive inline and external docs
5. **Logging**: Centralized logging for debugging

## Data Security, Governance & Protection

### Security Measures
1. **Network Isolation**: Docker networks for service isolation
2. **Authentication**: API key authentication for API access
3. **Encryption**: TLS for data in transit (production)
4. **Access Control**: Role-based access to databases
5. **Environment Variables**: Sensitive data in .env files (not committed)

### Data Governance
1. **Schema Registry**: Kafka schema registry for data contracts
2. **Data Lineage**: Tracking data flow through the system
3. **Audit Logging**: Record all data access and modifications
4. **Data Retention**: Configurable retention policies
5. **Compliance**: GDPR-ready with data anonymization capabilities

### Data Protection
1. **Backup Strategy**: Automated database backups
2. **Disaster Recovery**: Multi-zone deployment capability
3. **Data Validation**: Quality checks at each stage
4. **Immutability**: Event sourcing pattern with Kafka

## Data Source

### Selected Dataset
**Source**: Real-time IoT Sensor Simulation (Custom Generator)

**Characteristics**:
- **Volume**: Configurable (default: 100 records/second → 8.6M/day)
- **Time-Referenced**: Timestamp for each data point
- **Data Types**: Temperature, humidity, pressure, vibration, energy consumption
- **Sensors**: 50 simulated IoT devices
- **Pattern**: Realistic variations with anomaly injection

**Real-time Streaming**:
- Continuous data generation
- Simulated sensor failures and anomalies
- Configurable data rate and patterns
- Producer sends directly to Kafka

### Alternative Approaches
1. **Static Dataset Replay**: Load CSV from Kaggle and replay with timestamps
2. **Public APIs**: Weather/financial data APIs
3. **Hybrid**: Static data augmented with real-time modifications

## Aggregation & Windowing Functions

### Windowing Strategies
1. **Tumbling Windows**: Fixed-size, non-overlapping (5-minute intervals)
2. **Sliding Windows**: Overlapping windows (1-hour window, 15-min slide)
3. **Session Windows**: Activity-based windows (idle timeout: 30 minutes)

### Aggregation Functions
1. **Statistical Aggregates**:
   - AVG, MIN, MAX, SUM, COUNT
   - Standard deviation, percentiles
   
2. **Time-based Aggregates**:
   - Records per minute/hour
   - Moving averages (5-min, 15-min, 1-hour)
   
3. **Custom Aggregates**:
   - Anomaly detection scores
   - Device health indicators
   - Trend calculations

### Processing Logic
```
Raw Data → Kafka Topic → Spark Streaming
    ↓
Window Operations (5-min tumbling)
    ↓
Aggregations (avg, min, max, count)
    ↓
Quality Checks & Enrichment
    ↓
PostgreSQL (persistence) + Redis (caching)
    ↓
FastAPI → Frontend Application
```

## Docker Images

| Service | Image | Justification |
|---------|-------|---------------|
| Kafka | `confluentinc/cp-kafka:7.5.0` | Official Confluent Platform, production-ready |
| Zookeeper | `confluentinc/cp-zookeeper:7.5.0` | Matches Kafka version, stability |
| Spark | `bitnami/spark:3.5.0` | Well-maintained, easy configuration |
| PostgreSQL | `postgres:16-alpine` | Lightweight, latest stable version |
| Redis | `redis:7-alpine` | Lightweight, high performance |
| Data Simulator | Custom (`python:3.11-slim`) | Lightweight Python base |
| API Service | Custom (`python:3.11-slim`) | Matches simulator environment |

### Image Modifications
- Custom images built on top of base images
- Application code copied into containers
- Dependencies installed via requirements.txt
- Configuration mounted via volumes

## System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                         DATA SOURCES                                 │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │  IoT Sensor Simulator (50 Devices)                           │  │
│  │  - Temperature, Humidity, Pressure, Vibration, Energy        │  │
│  └──────────────────────────────────────────────────────────────┘  │
└──────────────────────────┬──────────────────────────────────────────┘
                           │ Continuous Stream (100 msg/sec)
                           ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    INGESTION LAYER                                   │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                   Apache Kafka Cluster                        │  │
│  │  Topic: sensor-data-raw                                       │  │
│  │  Partitions: 3  | Replication: 2                             │  │
│  └──────────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                    Zookeeper                                  │  │
│  └──────────────────────────────────────────────────────────────┘  │
└──────────────────────────┬──────────────────────────────────────────┘
                           │ Subscribe to Topics
                           ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    PROCESSING LAYER                                  │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │            Apache Spark Structured Streaming                  │  │
│  │  - Windowing (5-min tumbling, 1-hour sliding)                │  │
│  │  - Aggregations (avg, min, max, count, stddev)               │  │
│  │  - Stateful Processing                                        │  │
│  │  - Anomaly Detection                                          │  │
│  └──────────────────────────────────────────────────────────────┘  │
└──────────────┬────────────────────────┬─────────────────────────────┘
               │                        │
               ▼                        ▼
┌──────────────────────────┐  ┌──────────────────────────┐
│    STORAGE LAYER         │  │    CACHING LAYER         │
│  ┌────────────────────┐  │  │  ┌────────────────────┐  │
│  │   PostgreSQL       │  │  │  │      Redis         │  │
│  │  - Aggregated Data │  │  │  │  - Real-time Cache │  │
│  │  - Historical Data │  │  │  │  - Fast Queries    │  │
│  └────────────────────┘  │  │  └────────────────────┘  │
└──────────┬───────────────┘  └──────────┬───────────────┘
           │                              │
           └──────────────┬───────────────┘
                          ▼
          ┌─────────────────────────────────────┐
          │       API/DELIVERY LAYER            │
          │  ┌───────────────────────────────┐  │
          │  │        FastAPI Service        │  │
          │  │  - REST API Endpoints         │  │
          │  │  - WebSocket Real-time Stream │  │
          │  │  - Authentication             │  │
          │  └───────────────────────────────┘  │
          └──────────────┬──────────────────────┘
                         │ HTTP/WebSocket
                         ▼
          ┌─────────────────────────────────────┐
          │    FRONTEND APPLICATION              │
          │  - Real-time Dashboard               │
          │  - Visualizations                    │
          │  - Alerts & Notifications            │
          └──────────────────────────────────────┘

Cross-Cutting Concerns:
├── Monitoring: Health checks, metrics collection
├── Logging: Centralized logging across services
├── Security: Network isolation, authentication, encryption
└── Orchestration: Docker Compose for deployment
```

## Advantages & Disadvantages

### Advantages
✅ **Scalability**: Horizontal scaling at each layer  
✅ **Reliability**: Fault tolerance through Kafka replication and Spark checkpointing  
✅ **Maintainability**: Clear separation of concerns, modular design  
✅ **Flexibility**: Easy to add new data sources or processing logic  
✅ **Performance**: High throughput with in-memory processing  
✅ **Reproducibility**: Complete IaC with Docker Compose  
✅ **Real-time**: Sub-second latency for critical metrics  

### Disadvantages
❌ **Complexity**: Multiple components require orchestration and monitoring  
❌ **Resource Intensive**: Kafka and Spark require significant memory/CPU  
❌ **Learning Curve**: Team needs expertise in multiple technologies  
❌ **Operational Overhead**: More services = more potential failure points  
❌ **Local Development**: Resource-intensive for development machines  
❌ **Cost**: Higher infrastructure costs in production  

### Mitigation Strategies
- Comprehensive documentation and training
- Automated deployment and monitoring
- Resource optimization and tuning
- Development profiles with reduced resources
- Cloud-managed services for production

## Getting Started

### Prerequisites
- Docker Desktop 24.0+
- Docker Compose 2.20+
- Git 2.40+
- 16GB RAM recommended
- 20GB free disk space

### Quick Start
```bash
# Clone repository
git clone <repository-url>
cd Project2

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Access services
# - Kafka: localhost:9092
# - API: http://localhost:8000
# - API Docs: http://localhost:8000/docs
# - PostgreSQL: localhost:5432
# - Redis: localhost:6379

# Stop all services
docker-compose down
```

## Project Structure
```
Project2/
├── data-simulator/          # Data generation service
├── kafka-setup/             # Kafka configurations
├── spark-processor/         # Spark streaming jobs
├── api-service/             # FastAPI delivery service
├── docker-compose.yml       # Orchestration configuration
├── docs/                    # Additional documentation
├── tests/                   # Integration tests
└── README.md               # This file
```

## Development Roadmap

### Phase 2: Development
- [x] Git repository initialization
- [ ] Docker environment setup
- [ ] Data simulator implementation
- [ ] Kafka configuration and topics
- [ ] Spark streaming jobs
- [ ] Database schemas and migrations
- [ ] FastAPI endpoints
- [ ] Integration testing

### Phase 3: Finalization
- [ ] Performance optimization
- [ ] Security hardening
- [ ] Comprehensive documentation
- [ ] Reflection and lessons learned
- [ ] Batch processing strategy design

## Future Enhancements (Batch Processing)

### Strategy for Second Data Pipeline
**Lambda Architecture Approach**:

1. **Batch Layer**:
   - Apache Spark Batch jobs (daily/hourly)
   - Historical data processing
   - Complex analytics and ML model training
   - Storage: Data Lake (Parquet files)

2. **Integration Points**:
   - Kafka topics consumed by both streaming and batch
   - Batch results merged with real-time views
   - Unified API layer serving both pipelines

3. **Benefits**:
   - Comprehensive analytics capabilities
   - Reprocessing capability for corrections
   - Cost optimization for non-real-time insights

## Contributing
This is an academic project. For questions or suggestions, please contact the project maintainer.

## License
Academic Project - IU International University of Applied Sciences

## Author
Rohan - Data Engineering Project

---
**Last Updated**: October 23, 2025
