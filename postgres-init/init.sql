-- Initialize database schema for streaming data

-- Create sensor_aggregates table
CREATE TABLE IF NOT EXISTS sensor_aggregates (
    id SERIAL PRIMARY KEY,
    window_start TIMESTAMP NOT NULL,
    window_end TIMESTAMP NOT NULL,
    sensor_type VARCHAR(50) NOT NULL,
    location VARCHAR(100) NOT NULL,
    avg_value DOUBLE PRECISION,
    min_value DOUBLE PRECISION,
    max_value DOUBLE PRECISION,
    record_count INTEGER,
    stddev_value DOUBLE PRECISION,
    anomaly_count INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_sensor_agg_window_start ON sensor_aggregates(window_start);
CREATE INDEX IF NOT EXISTS idx_sensor_agg_type ON sensor_aggregates(sensor_type);
CREATE INDEX IF NOT EXISTS idx_sensor_agg_location ON sensor_aggregates(location);
CREATE INDEX IF NOT EXISTS idx_sensor_agg_composite ON sensor_aggregates(sensor_type, location, window_start);

-- Create raw_sensor_data table for backup/audit
CREATE TABLE IF NOT EXISTS raw_sensor_data (
    id SERIAL PRIMARY KEY,
    sensor_id VARCHAR(50) NOT NULL,
    sensor_type VARCHAR(50) NOT NULL,
    location VARCHAR(100) NOT NULL,
    timestamp TIMESTAMP NOT NULL,
    value DOUBLE PRECISION,
    unit VARCHAR(20),
    is_anomaly BOOLEAN DEFAULT FALSE,
    status VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create index on timestamp for time-series queries
CREATE INDEX IF NOT EXISTS idx_raw_sensor_timestamp ON raw_sensor_data(timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_raw_sensor_id ON raw_sensor_data(sensor_id);

-- Create materialized view for hourly statistics
CREATE MATERIALIZED VIEW IF NOT EXISTS hourly_sensor_stats AS
SELECT 
    date_trunc('hour', window_start) as hour,
    sensor_type,
    location,
    AVG(avg_value) as avg_hourly_value,
    MIN(min_value) as min_hourly_value,
    MAX(max_value) as max_hourly_value,
    SUM(record_count) as total_records,
    SUM(anomaly_count) as total_anomalies
FROM sensor_aggregates
GROUP BY date_trunc('hour', window_start), sensor_type, location;

-- Create index on materialized view
CREATE INDEX IF NOT EXISTS idx_hourly_stats_hour ON hourly_sensor_stats(hour);

-- Grant permissions
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO datauser;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO datauser;

-- Insert some initial test data (optional)
-- This can be removed in production
INSERT INTO sensor_aggregates (window_start, window_end, sensor_type, location, avg_value, min_value, max_value, record_count, stddev_value, anomaly_count)
VALUES 
    (CURRENT_TIMESTAMP - INTERVAL '5 minutes', CURRENT_TIMESTAMP, 'temperature', 'Building-A', 25.5, 20.0, 30.0, 100, 2.5, 2)
ON CONFLICT DO NOTHING;

-- Log initialization
DO $$
BEGIN
    RAISE NOTICE 'Database schema initialized successfully';
END $$;
