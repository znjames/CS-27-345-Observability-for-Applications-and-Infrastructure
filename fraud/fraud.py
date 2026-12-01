import json
import logging
import os
import random
import time

from kafka import KafkaConsumer, KafkaProducer
from kafka.errors import KafkaError

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("fraud")

KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
KAFKA_TRANSACTIONS_TOPIC = os.getenv("KAFKA_TRANSACTIONS_TOPIC", "transactions")
KAFKA_ALERTS_TOPIC = os.getenv("KAFKA_ALERTS_TOPIC", "alerts")


# The chance a transaction is flagged
FRAUD_RATE = float(os.getenv("FRAUD_RATE", "0.1"))  


def connect(factory, **kwargs):
    """Retry connecting until Kafka is up"""
    while True:
        try:
            return factory(bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS, **kwargs)
        except KafkaError as e:
            logger.warning(f"Kafka not available yet ({e}), retrying in 5s")
            time.sleep(5)

# Produce alerts for the alerts topic
producer = connect(KafkaProducer, value_serializer=lambda v: json.dumps(v).encode("utf-8"))

# Join the fraud-detection group
consumer = connect(
    KafkaConsumer,
    group_id="fraud-detection",
    value_deserializer=lambda v: json.loads(v),
)

# Subscribe to transactions topic
consumer.subscribe([KAFKA_TRANSACTIONS_TOPIC])
logger.info(f"Fraud detection consuming '{KAFKA_TRANSACTIONS_TOPIC}'")

# Consume messages from transactions as they come in
for message in consumer:
    transaction = message.value
    if random.random() < FRAUD_RATE:
        logger.warning(f"Fraud detected on transaction {transaction['transaction_id']}")
        producer.send(KAFKA_ALERTS_TOPIC, value=transaction)
