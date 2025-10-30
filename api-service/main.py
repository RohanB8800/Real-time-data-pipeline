"""
FastAPI Service for Real-time Data Delivery
Provides REST API and WebSocket endpoints for accessing processed sensor data
"""
import os
import json
import logging
from datetime import datetime, timedelta
from typing import List, Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Depends, WebSocket, WebSocketDisconnect, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import redis
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, func, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Database setup
Base = declarative_base()

# Pydantic models
class SensorAggregate(BaseModel):
    """Model for sensor aggregate data"""
    id: Optional[int] = None
    window_start: datetime
    window_end: datetime
    sensor_type: str
    location: str
    avg_value: Optional[float] = None
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    record_count: Optional[int] = None
    stddev_value: Optional[float] = None
    anomaly_count: Optional[int] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    timestamp: datetime
    services: dict


class StatsResponse(BaseModel):
    """Statistics response"""
    total_records: int
    sensor_types: List[str]
    locations: List[str]
    time_range: dict


# SQLAlchemy models
class SensorAggregateDB(Base):
    """Database model for sensor aggregates"""
    __tablename__ = "sensor_aggregates"
    
    id = Column(Integer, primary_key=True, index=True)
    window_start = Column(DateTime, nullable=False, index=True)
    window_end = Column(DateTime, nullable=False)
    sensor_type = Column(String(50), nullable=False, index=True)
    location = Column(String(100), nullable=False, index=True)
    avg_value = Column(Float)
    min_value = Column(Float)
    max_value = Column(Float)
    record_count = Column(Integer)
    stddev_value = Column(Float)
    anomaly_count = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)


# Database connection
def get_database_url():
    """Construct database URL from environment variables"""
    host = os.getenv('POSTGRES_HOST', 'postgres')
    port = os.getenv('POSTGRES_PORT', '5432')
    db = os.getenv('POSTGRES_DB', 'streaming_db')
    user = os.getenv('POSTGRES_USER', 'datauser')
    password = os.getenv('POSTGRES_PASSWORD', 'datapassword123')
    
    return f"postgresql://{user}:{password}@{host}:{port}/{db}"


# Redis connection
def get_redis_client():
    """Create Redis client"""
    host = os.getenv('REDIS_HOST', 'redis')
    port = int(os.getenv('REDIS_PORT', '6379'))
    
    return redis.Redis(
        host=host,
        port=port,
        decode_responses=True,
        socket_connect_timeout=5
    )


# Global database engine
engine = create_engine(get_database_url(), pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Global Redis client
redis_client = get_redis_client()


# Dependency to get DB session
def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Lifespan context manager
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    logger.info("Starting API service...")
    logger.info(f"Database URL: {get_database_url()}")
    logger.info(f"Redis: {os.getenv('REDIS_HOST', 'redis')}:{os.getenv('REDIS_PORT', '6379')}")
    yield
    # Shutdown
    logger.info("Shutting down API service...")


# Create FastAPI app
app = FastAPI(
    title="Real-time Sensor Data API",
    description="API for accessing real-time and aggregated sensor data",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# WebSocket manager
class ConnectionManager:
    """Manages WebSocket connections"""
    
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"WebSocket connected. Total connections: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
        logger.info(f"WebSocket disconnected. Total connections: {len(self.active_connections)}")
    
    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception as e:
                logger.error(f"Error broadcasting to WebSocket: {e}")


manager = ConnectionManager()


# API Endpoints

@app.get("/", tags=["Root"])
async def root():
    """Root endpoint"""
    return {
        "message": "Real-time Sensor Data API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Health check endpoint"""
    services = {}
    
    # Check PostgreSQL
    try:
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        db.close()
        services["postgresql"] = "healthy"
    except Exception as e:
        services["postgresql"] = f"unhealthy: {str(e)}"
    
    # Check Redis
    try:
        redis_client.ping()
        services["redis"] = "healthy"
    except Exception as e:
        services["redis"] = f"unhealthy: {str(e)}"
    
    status = "healthy" if all(s == "healthy" for s in services.values()) else "degraded"
    
    return HealthResponse(
        status=status,
        timestamp=datetime.utcnow(),
        services=services
    )


@app.get("/stats", response_model=StatsResponse, tags=["Statistics"])
async def get_statistics(db: Session = Depends(get_db)):
    """Get overall statistics"""
    try:
        # Get total records
        total_records = db.query(SensorAggregateDB).count()
        
        # Get unique sensor types
        sensor_types = [row[0] for row in db.query(SensorAggregateDB.sensor_type).distinct().all()]
        
        # Get unique locations
        locations = [row[0] for row in db.query(SensorAggregateDB.location).distinct().all()]
        
        # Get time range
        first_record = db.query(SensorAggregateDB).order_by(SensorAggregateDB.window_start).first()
        last_record = db.query(SensorAggregateDB).order_by(SensorAggregateDB.window_start.desc()).first()
        
        time_range = {}
        if first_record and last_record:
            time_range = {
                "start": first_record.window_start.isoformat(),
                "end": last_record.window_start.isoformat()
            }
        
        return StatsResponse(
            total_records=total_records,
            sensor_types=sensor_types,
            locations=locations,
            time_range=time_range
        )
    except Exception as e:
        logger.error(f"Error getting statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/aggregates", response_model=List[SensorAggregate], tags=["Data"])
async def get_aggregates(
    sensor_type: Optional[str] = Query(None, description="Filter by sensor type"),
    location: Optional[str] = Query(None, description="Filter by location"),
    hours: int = Query(24, description="Number of hours to look back"),
    limit: int = Query(100, description="Maximum number of records"),
    db: Session = Depends(get_db)
):
    """Get aggregated sensor data"""
    try:
        # Build query
        query = db.query(SensorAggregateDB)
        
        # Apply filters
        if sensor_type:
            query = query.filter(SensorAggregateDB.sensor_type == sensor_type)
        
        if location:
            query = query.filter(SensorAggregateDB.location == location)
        
        # Time filter
        cutoff_time = datetime.utcnow() - timedelta(hours=hours)
        query = query.filter(SensorAggregateDB.window_start >= cutoff_time)
        
        # Order and limit
        query = query.order_by(SensorAggregateDB.window_start.desc()).limit(limit)
        
        # Execute query
        results = query.all()
        
        return [SensorAggregate.from_orm(record) for record in results]
    
    except Exception as e:
        logger.error(f"Error fetching aggregates: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/aggregates/latest", response_model=List[SensorAggregate], tags=["Data"])
async def get_latest_aggregates(
    db: Session = Depends(get_db)
):
    """Get latest aggregates for each sensor type and location"""
    try:
        # Get latest record for each combination
        subquery = db.query(
            SensorAggregateDB.sensor_type,
            SensorAggregateDB.location,
            func.max(SensorAggregateDB.window_start).label('max_time')
        ).group_by(
            SensorAggregateDB.sensor_type,
            SensorAggregateDB.location
        ).subquery()
        
        query = db.query(SensorAggregateDB).join(
            subquery,
            (SensorAggregateDB.sensor_type == subquery.c.sensor_type) &
            (SensorAggregateDB.location == subquery.c.location) &
            (SensorAggregateDB.window_start == subquery.c.max_time)
        )
        
        results = query.all()
        
        return [SensorAggregate.from_orm(record) for record in results]
    
    except Exception as e:
        logger.error(f"Error fetching latest aggregates: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/aggregates/redis", tags=["Data"])
async def get_redis_cache():
    """Get recent data from Redis cache"""
    try:
        # Get all keys matching pattern
        keys = redis_client.keys("sensor_agg:*")
        
        if not keys:
            return {"message": "No data in cache", "records": []}
        
        # Get values
        records = []
        for key in keys[:100]:  # Limit to 100 records
            value = redis_client.get(key)
            if value:
                records.append(json.loads(value))
        
        return {
            "message": f"Retrieved {len(records)} records from cache",
            "records": records
        }
    
    except Exception as e:
        logger.error(f"Error fetching from Redis: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.websocket("/ws/live")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time data streaming"""
    await manager.connect(websocket)
    try:
        while True:
            # In a real implementation, you would:
            # 1. Subscribe to Kafka topic
            # 2. Forward messages to WebSocket clients
            # For now, we'll send periodic updates from database
            
            db = SessionLocal()
            try:
                # Get latest 10 records
                latest = db.query(SensorAggregateDB).order_by(
                    SensorAggregateDB.window_start.desc()
                ).limit(10).all()
                
                data = [SensorAggregate.from_orm(record).dict() for record in latest]
                
                # Send to client
                await websocket.send_json({
                    "timestamp": datetime.utcnow().isoformat(),
                    "data": data
                })
                
            finally:
                db.close()
            
            # Wait before next update
            await asyncio.sleep(5)
            
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        manager.disconnect(websocket)


if __name__ == "__main__":
    import uvicorn
    import asyncio
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
