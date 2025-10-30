FROM apache/spark:3.5.0

USER root

# Install Python dependencies
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# Copy application code
COPY . /app
WORKDIR /app

# Set environment variables
ENV PYTHONUNBUFFERED=1

# Run the Spark streaming job
CMD ["/opt/spark/bin/spark-submit", \
     "--packages", "org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0,org.postgresql:postgresql:42.6.0", \
     "--conf", "spark.sql.streaming.checkpointLocation=/tmp/spark-checkpoints", \
     "processor.py"]
