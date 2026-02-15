import json
from confluent_kafka import Producer

# Optimized producer configuration
producer = Producer({
    "bootstrap.servers": "localhost:9092",
    "batch.num.messages": 500,        # Max messages per batch
    "queue.buffering.max.kbytes": 10240,  # 10 MB internal buffer
    "batch.size": 32768,               # 32 KB per batch
    "linger.ms": 50,               # 20 ms max wait per batch
     "acks": 1
})

TOPIC = "user-password"

def send_password(user_id: int, password: str):
    """
    Queue password message to Kafka asynchronously.
    No flush per message → avoids blocking.
    """
    message = {
        "user_id": user_id,
        "password": password
    }

    # Produce asynchronously
    producer.produce(
        TOPIC,
        json.dumps(message).encode("utf-8")
    )

    # producer.flush()


# Optional: call this at the end of your script or batch to ensure all messages are sent
def flush_producer():
    """
    Flush any remaining messages in the producer buffer.
    Blocks only once at the very end.
    """
    producer.flush()


def send_user_create(name: str, email: str, password: str):
    payload = {
        "name": name,
        "email": email,
        "password": password
    }

    producer.produce(
        TOPIC,
        json.dumps(payload).encode("utf-8")
    )
