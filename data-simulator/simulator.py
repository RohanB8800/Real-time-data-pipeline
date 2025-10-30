"""
Real-time IoT Sensor Data Simulator
Generates continuous stream of sensor data from multiple IoT devices
"""
import os
import json
import time
import logging
from datetime import datetime
from typing import Dict, List
import numpy as np
from kafka import KafkaProducer
from kafka.errors import KafkaError

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class IoTSensorSimulator:
    """Simulates IoT sensor data for multiple devices"""
    
    def __init__(
        self,
        kafka_bootstrap_servers: str,
        kafka_topic: str,
        num_sensors: int = 50,
        data_rate: int = 100,  # messages per second
        anomaly_rate: float = 0.05
    ):
        self.kafka_bootstrap_servers = kafka_bootstrap_servers
        self.kafka_topic = kafka_topic
        self.num_sensors = num_sensors
        self.data_rate = data_rate
        self.anomaly_rate = anomaly_rate
        self.producer = None
        
        # Sensor configuration
        self.sensor_types = ['temperature', 'humidity', 'pressure', 'vibration', 'energy']
        self.locations = ['Building-A', 'Building-B', 'Building-C', 'Warehouse', 'Factory']
        
        # Initialize sensor states
        self.sensor_states = self._initialize_sensors()
        
    def _initialize_sensors(self) -> List[Dict]:
        """Initialize sensor configurations"""
        sensors = []
        for i in range(self.num_sensors):
            sensor = {
                'sensor_id': f'SENSOR-{i+1:04d}',
                'type': np.random.choice(self.sensor_types),
                'location': np.random.choice(self.locations),
                'baseline': np.random.uniform(20, 30),  # Base value
                'noise_level': np.random.uniform(0.5, 2.0),  # Noise amplitude
                'drift_rate': np.random.uniform(-0.01, 0.01),  # Slow drift
                'last_value': None,
                'is_active': True
            }
            sensors.append(sensor)
        return sensors
    
    def _connect_kafka(self):
        """Establish connection to Kafka"""
        max_retries = 10
        retry_delay = 5
        
        for attempt in range(max_retries):
            try:
                self.producer = KafkaProducer(
                    bootstrap_servers=self.kafka_bootstrap_servers,
                    value_serializer=lambda v: json.dumps(v).encode('utf-8'),
                    acks='all',
                    retries=3,
                    max_in_flight_requests_per_connection=1
                )
                logger.info(f"Successfully connected to Kafka at {self.kafka_bootstrap_servers}")
                return True
            except KafkaError as e:
                logger.warning(f"Attempt {attempt + 1}/{max_retries}: Failed to connect to Kafka: {e}")
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                else:
                    logger.error("Failed to connect to Kafka after maximum retries")
                    raise
    
    def _generate_sensor_reading(self, sensor: Dict) -> Dict:
        """Generate a single sensor reading"""
        timestamp = datetime.utcnow()
        
        # Base value with drift
        base_value = sensor['baseline'] + (time.time() % 86400) * sensor['drift_rate']
        
        # Add realistic noise
        noise = np.random.normal(0, sensor['noise_level'])
        
        # Add periodic variation (daily cycle)
        daily_cycle = 5 * np.sin(2 * np.pi * (time.time() % 86400) / 86400)
        
        # Calculate value
        value = base_value + noise + daily_cycle
        
        # Inject anomalies
        is_anomaly = np.random.random() < self.anomaly_rate
        if is_anomaly:
            value += np.random.uniform(-10, 10)
        
        # Apply sensor-specific bounds
        if sensor['type'] == 'temperature':
            value = np.clip(value, -20, 60)
            unit = '°C'
        elif sensor['type'] == 'humidity':
            value = np.clip(value, 0, 100)
            unit = '%'
        elif sensor['type'] == 'pressure':
            value = np.clip(value, 900, 1100)
            unit = 'hPa'
        elif sensor['type'] == 'vibration':
            value = np.clip(value, 0, 50)
            unit = 'mm/s'
        elif sensor['type'] == 'energy':
            value = np.clip(value, 0, 100)
            unit = 'kWh'
        else:
            unit = 'unit'
        
        # Update sensor state
        sensor['last_value'] = value
        
        # Create reading
        reading = {
            'sensor_id': sensor['sensor_id'],
            'sensor_type': sensor['type'],
            'location': sensor['location'],
            'timestamp': timestamp.isoformat(),
            'value': round(float(value), 2),
            'unit': unit,
            'is_anomaly': is_anomaly,
            'status': 'active' if sensor['is_active'] else 'inactive'
        }
        
        return reading
    
    def _send_to_kafka(self, reading: Dict):
        """Send reading to Kafka"""
        try:
            future = self.producer.send(self.kafka_topic, value=reading)
            # Wait for send to complete (with timeout)
            future.get(timeout=10)
        except Exception as e:
            logger.error(f"Failed to send message to Kafka: {e}")
    
    def run(self):
        """Run the simulator"""
        logger.info(f"Starting IoT Sensor Simulator with {self.num_sensors} sensors")
        logger.info(f"Target data rate: {self.data_rate} messages/second")
        logger.info(f"Kafka topic: {self.kafka_topic}")
        
        # Connect to Kafka
        self._connect_kafka()
        
        # Calculate delay between messages
        message_delay = 1.0 / self.data_rate if self.data_rate > 0 else 0.1
        
        message_count = 0
        start_time = time.time()
        
        try:
            while True:
                loop_start = time.time()
                
                # Randomly select a sensor
                sensor = np.random.choice(self.sensor_states)
                
                # Generate and send reading
                reading = self._generate_sensor_reading(sensor)
                self._send_to_kafka(reading)
                
                message_count += 1
                
                # Log progress every 1000 messages
                if message_count % 1000 == 0:
                    elapsed = time.time() - start_time
                    rate = message_count / elapsed
                    logger.info(f"Sent {message_count} messages | Rate: {rate:.2f} msg/sec")
                
                # Sleep to maintain target data rate
                loop_duration = time.time() - loop_start
                sleep_time = max(0, message_delay - loop_duration)
                time.sleep(sleep_time)
                
        except KeyboardInterrupt:
            logger.info("Simulator stopped by user")
        except Exception as e:
            logger.error(f"Simulator error: {e}")
        finally:
            if self.producer:
                self.producer.flush()
                self.producer.close()
                logger.info("Kafka producer closed")


def main():
    """Main entry point"""
    # Load configuration from environment variables
    kafka_servers = os.getenv('KAFKA_BOOTSTRAP_SERVERS', 'localhost:9092')
    kafka_topic = os.getenv('KAFKA_TOPIC_RAW', 'sensor-data-raw')
    num_sensors = int(os.getenv('SIMULATOR_SENSORS_COUNT', '50'))
    data_rate = int(os.getenv('SIMULATOR_DATA_RATE', '100'))
    anomaly_rate = float(os.getenv('SIMULATOR_ANOMALY_RATE', '0.05'))
    
    logger.info("="*60)
    logger.info("IoT Sensor Data Simulator")
    logger.info("="*60)
    logger.info(f"Configuration:")
    logger.info(f"  Kafka Servers: {kafka_servers}")
    logger.info(f"  Kafka Topic: {kafka_topic}")
    logger.info(f"  Number of Sensors: {num_sensors}")
    logger.info(f"  Data Rate: {data_rate} msg/sec")
    logger.info(f"  Anomaly Rate: {anomaly_rate*100:.1f}%")
    logger.info("="*60)
    
    # Create and run simulator
    simulator = IoTSensorSimulator(
        kafka_bootstrap_servers=kafka_servers,
        kafka_topic=kafka_topic,
        num_sensors=num_sensors,
        data_rate=data_rate,
        anomaly_rate=anomaly_rate
    )
    
    simulator.run()


if __name__ == '__main__':
    main()
