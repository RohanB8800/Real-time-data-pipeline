"""
Spark Structured Streaming Processor
Processes real-time sensor data from Kafka, performs aggregations, and stores results
"""
import os
import json
import logging
from datetime import datetime
from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, from_json, window, avg, min as spark_min, max as spark_max,
    count, stddev, current_timestamp, to_timestamp, sum as spark_sum
)
from pyspark.sql.types import (
    StructType, StructField, StringType, DoubleType, 
    BooleanType, TimestampType
)
import redis

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class SensorDataProcessor:
    """Processes streaming sensor data using Spark Structured Streaming"""
    
    def __init__(self):
        # Load configuration
        self.kafka_bootstrap_servers = os.getenv('KAFKA_BOOTSTRAP_SERVERS', 'kafka:9092')
        self.kafka_topic_raw = os.getenv('KAFKA_TOPIC_RAW', 'sensor-data-raw')
        self.kafka_topic_aggregated = os.getenv('KAFKA_TOPIC_AGGREGATED', 'sensor-data-aggregated')
        self.postgres_host = os.getenv('POSTGRES_HOST', 'postgres')
        self.postgres_port = os.getenv('POSTGRES_PORT', '5432')
        self.postgres_db = os.getenv('POSTGRES_DB', 'streaming_db')
        self.postgres_user = os.getenv('POSTGRES_USER', 'datauser')
        self.postgres_password = os.getenv('POSTGRES_PASSWORD', 'datapassword123')
        self.redis_host = os.getenv('REDIS_HOST', 'redis')
        self.redis_port = int(os.getenv('REDIS_PORT', '6379'))
        self.checkpoint_dir = os.getenv('SPARK_CHECKPOINT_DIR', '/tmp/spark-checkpoints')
        
        # Initialize Spark session
        self.spark = self._create_spark_session()
        
        # Initialize Redis client
        self.redis_client = redis.Redis(
            host=self.redis_host,
            port=self.redis_port,
            decode_responses=True
        )
        
        # Define schema for sensor data
        self.sensor_schema = StructType([
            StructField("sensor_id", StringType(), True),
            StructField("sensor_type", StringType(), True),
            StructField("location", StringType(), True),
            StructField("timestamp", StringType(), True),
            StructField("value", DoubleType(), True),
            StructField("unit", StringType(), True),
            StructField("is_anomaly", BooleanType(), True),
            StructField("status", StringType(), True)
        ])
    
    def _create_spark_session(self) -> SparkSession:
        """Create and configure Spark session"""
        logger.info("Creating Spark session...")
        
        spark = SparkSession.builder \
            .appName("SensorDataProcessor") \
            .config("spark.sql.streaming.checkpointLocation", self.checkpoint_dir) \
            .config("spark.sql.shuffle.partitions", "4") \
            .config("spark.streaming.stopGracefullyOnShutdown", "true") \
            .getOrCreate()
        
        spark.sparkContext.setLogLevel("WARN")
        logger.info("Spark session created successfully")
        
        return spark
    
    def read_from_kafka(self):
        """Read streaming data from Kafka"""
        logger.info(f"Reading from Kafka topic: {self.kafka_topic_raw}")
        
        df = self.spark \
            .readStream \
            .format("kafka") \
            .option("kafka.bootstrap.servers", self.kafka_bootstrap_servers) \
            .option("subscribe", self.kafka_topic_raw) \
            .option("startingOffsets", "latest") \
            .option("failOnDataLoss", "false") \
            .load()
        
        # Parse JSON data
        parsed_df = df.select(
            from_json(col("value").cast("string"), self.sensor_schema).alias("data")
        ).select("data.*")
        
        # Convert timestamp string to TimestampType
        parsed_df = parsed_df.withColumn(
            "timestamp",
            to_timestamp(col("timestamp"), "yyyy-MM-dd'T'HH:mm:ss.SSSSSS")
        )
        
        logger.info("Successfully configured Kafka stream")
        return parsed_df
    
    def apply_transformations(self, df):
        """Apply data quality checks and enrichment"""
        logger.info("Applying transformations...")
        
        # Filter out invalid records
        df_clean = df.filter(
            (col("value").isNotNull()) &
            (col("sensor_id").isNotNull()) &
            (col("timestamp").isNotNull())
        )
        
        # Add processing timestamp
        df_enriched = df_clean.withColumn("processed_at", current_timestamp())
        
        return df_enriched
    
    def aggregate_data(self, df):
        """Perform windowed aggregations"""
        logger.info("Performing windowed aggregations...")
        
        # 5-minute tumbling window aggregations
        aggregated = df \
            .withWatermark("timestamp", "10 minutes") \
            .groupBy(
                window(col("timestamp"), "5 minutes"),
                col("sensor_type"),
                col("location")
            ) \
            .agg(
                avg("value").alias("avg_value"),
                spark_min("value").alias("min_value"),
                spark_max("value").alias("max_value"),
                count("*").alias("record_count"),
                stddev("value").alias("stddev_value"),
                spark_sum(col("is_anomaly").cast("int")).alias("anomaly_count")
            ) \
            .select(
                col("window.start").alias("window_start"),
                col("window.end").alias("window_end"),
                col("sensor_type"),
                col("location"),
                col("avg_value"),
                col("min_value"),
                col("max_value"),
                col("record_count"),
                col("stddev_value"),
                col("anomaly_count")
            )
        
        return aggregated
    
    def write_to_postgres(self, df, table_name, checkpoint_location):
        """Write aggregated data to PostgreSQL"""
        logger.info(f"Writing to PostgreSQL table: {table_name}")
        
        jdbc_url = f"jdbc:postgresql://{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        
        query = df.writeStream \
            .foreachBatch(lambda batch_df, batch_id: self._write_batch_to_postgres(
                batch_df, batch_id, table_name, jdbc_url
            )) \
            .outputMode("update") \
            .option("checkpointLocation", f"{self.checkpoint_dir}/{checkpoint_location}") \
            .start()
        
        return query
    
    def _write_batch_to_postgres(self, batch_df, batch_id, table_name, jdbc_url):
        """Write a batch to PostgreSQL"""
        if batch_df.count() > 0:
            logger.info(f"Writing batch {batch_id} with {batch_df.count()} records to {table_name}")
            
            batch_df.write \
                .format("jdbc") \
                .option("url", jdbc_url) \
                .option("dbtable", table_name) \
                .option("user", self.postgres_user) \
                .option("password", self.postgres_password) \
                .option("driver", "org.postgresql.Driver") \
                .mode("append") \
                .save()
    
    def write_to_redis(self, df):
        """Write real-time metrics to Redis"""
        logger.info("Writing to Redis...")
        
        query = df.writeStream \
            .foreachBatch(lambda batch_df, batch_id: self._write_batch_to_redis(batch_df, batch_id)) \
            .outputMode("update") \
            .option("checkpointLocation", f"{self.checkpoint_dir}/redis_checkpoint") \
            .start()
        
        return query
    
    def _write_batch_to_redis(self, batch_df, batch_id):
        """Write a batch to Redis"""
        if batch_df.count() > 0:
            logger.info(f"Writing batch {batch_id} to Redis cache")
            
            # Convert to list of dictionaries
            records = batch_df.collect()
            
            for row in records:
                # Create Redis key
                key = f"sensor_agg:{row.sensor_type}:{row.location}:{row.window_start.strftime('%Y%m%d%H%M')}"
                
                # Create value
                value = {
                    'window_start': row.window_start.isoformat(),
                    'window_end': row.window_end.isoformat(),
                    'sensor_type': row.sensor_type,
                    'location': row.location,
                    'avg_value': float(row.avg_value) if row.avg_value else 0,
                    'min_value': float(row.min_value) if row.min_value else 0,
                    'max_value': float(row.max_value) if row.max_value else 0,
                    'record_count': int(row.record_count),
                    'anomaly_count': int(row.anomaly_count) if row.anomaly_count else 0
                }
                
                # Store in Redis with 1-hour expiration
                self.redis_client.setex(
                    key,
                    3600,  # 1 hour TTL
                    json.dumps(value)
                )
    
    def write_to_kafka(self, df):
        """Write aggregated data back to Kafka"""
        logger.info(f"Writing to Kafka topic: {self.kafka_topic_aggregated}")
        
        # Convert DataFrame to JSON
        df_json = df.selectExpr("to_json(struct(*)) AS value")
        
        query = df_json.writeStream \
            .format("kafka") \
            .option("kafka.bootstrap.servers", self.kafka_bootstrap_servers) \
            .option("topic", self.kafka_topic_aggregated) \
            .option("checkpointLocation", f"{self.checkpoint_dir}/kafka_checkpoint") \
            .outputMode("update") \
            .start()
        
        return query
    
    def run(self):
        """Run the streaming processor"""
        logger.info("="*60)
        logger.info("Starting Spark Streaming Processor")
        logger.info("="*60)
        logger.info(f"Configuration:")
        logger.info(f"  Kafka Servers: {self.kafka_bootstrap_servers}")
        logger.info(f"  Input Topic: {self.kafka_topic_raw}")
        logger.info(f"  Output Topic: {self.kafka_topic_aggregated}")
        logger.info(f"  PostgreSQL: {self.postgres_host}:{self.postgres_port}/{self.postgres_db}")
        logger.info(f"  Redis: {self.redis_host}:{self.redis_port}")
        logger.info(f"  Checkpoint Dir: {self.checkpoint_dir}")
        logger.info("="*60)
        
        try:
            # Read from Kafka
            raw_data = self.read_from_kafka()
            
            # Apply transformations
            clean_data = self.apply_transformations(raw_data)
            
            # Perform aggregations
            aggregated_data = self.aggregate_data(clean_data)
            
            # Write to multiple sinks
            postgres_query = self.write_to_postgres(
                aggregated_data,
                "sensor_aggregates",
                "postgres_checkpoint"
            )
            
            redis_query = self.write_to_redis(aggregated_data)
            
            kafka_query = self.write_to_kafka(aggregated_data)
            
            # Wait for termination
            logger.info("Streaming queries started. Waiting for termination...")
            self.spark.streams.awaitAnyTermination()
            
        except Exception as e:
            logger.error(f"Error in streaming processor: {e}")
            raise
        finally:
            logger.info("Shutting down Spark session...")
            self.spark.stop()


def main():
    """Main entry point"""
    processor = SensorDataProcessor()
    processor.run()


if __name__ == '__main__':
    main()
