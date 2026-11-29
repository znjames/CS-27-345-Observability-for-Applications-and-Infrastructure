FROM python:3.14-slim

WORKDIR /code

# Print logs immediately instead of buffering them
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Install zero code instrumentation
RUN opentelemetry-bootstrap -a install

COPY . .

CMD ["opentelemetry-instrument", \
    "--traces_exporter", "otlp", \
    "--metrics_exporter", "otlp", \
    "--logs_exporter", "otlp", \
    "--service_name", "fraud", \
    "python", "fraud.py"]
