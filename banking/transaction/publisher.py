import json
import logging
import os
import threading

from kafka import KafkaProducer
from kafka.errors import KafkaError

logger = logging.getLogger("banking")

KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
TRANSACTIONS_TOPIC = os.getenv("KAFKA_TRANSACTIONS_TOPIC", "transactions")

producer = None
producer_lock = threading.Lock()


def get_producer():
    """Create a kafka producer if this worker process doesn't have one"""
    global producer
    if producer is None:
        with producer_lock:
            if producer is None:
                producer = KafkaProducer(
                    bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS.split(","),
                    key_serializer=lambda k: str(k).encode("utf-8"),
                    value_serializer=lambda v: json.dumps(v).encode("utf-8"),
                    acks="all",
                    retries=5,
                )
    return producer


def on_send_error(exc):
    logger.error(f"Failed to publish transaction event: {exc}")


def publish_transaction(event):
    """Publish a transaction event and return true if it succeeds"""
    try:
        producer = get_producer()
        producer.send(
            TRANSACTIONS_TOPIC, key=event["user_id"], value=event
        ).add_errback(on_send_error)
        return True
    except KafkaError as e:
        logger.error(f"Kafka producer error: {e}")
        return False
