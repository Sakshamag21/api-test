import json
import time
from collections import deque

from confluent_kafka import Consumer
from sqlalchemy.orm import Session
from passlib.context import CryptContext

from app.database import SessionLocal
from app.models import User
from confluent_kafka import TopicPartition

def on_assign(consumer, partitions):
    print("ASSIGNED:", partitions)

def on_revoke(consumer, partitions):
    print("REVOKED:", partitions)
# -------------------------
# Config
# -------------------------
BATCH_SIZE = 50
REPORT_INTERVAL = 5

pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")

# -------------------------
# Kafka consumer
# -------------------------
consumer = Consumer({
    "bootstrap.servers": "localhost:9092",
    "group.id": "password-hasher",
    "auto.offset.reset": "earliest",
    "enable.auto.commit": False,
})

consumer.subscribe(["user-password"],
                    on_assign=on_assign,
                    on_revoke=on_revoke)

# -------------------------
# Metrics
# -------------------------
consume_timestamps = deque(maxlen=1000)
process_durations = deque(maxlen=1000)

total_consumed = 0
total_processed = 0


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def report_metrics():
    if len(consume_timestamps) > 1:
        consume_rate = len(consume_timestamps) / (
            consume_timestamps[-1] - consume_timestamps[0]
        )
    else:
        consume_rate = 0

    if process_durations:
        avg_process_time = sum(process_durations) / len(process_durations)
        process_rate = 1 / avg_process_time
    else:
        avg_process_time = 0
        process_rate = 0

    print(
        f"[METRICS] "
        f"Consumed={total_consumed} | "
        f"Processed={total_processed} | "
        f"ConsumeRate={consume_rate:.2f}/s | "
        f"ProcessRate={process_rate:.2f}/s | "
        f"AvgHash+DB={avg_process_time*1000:.2f} ms"
    )


def process_batch(batch):
    global total_processed

    start = time.time()
    db: Session = SessionLocal()

    try:
        for msg in batch:
            data = json.loads(msg.value())
            hashed = hash_password(data["password"])

            user = User(
                name=data["name"],
                email=data["email"],
                password=hashed,
                password_status="READY"
            )
            db.add(user)

        db.commit()
        total_processed += len(batch)

    except Exception as e:
        db.rollback()
        raise e

    finally:
        db.close()

    process_durations.append(time.time() - start)


def run():
    global total_consumed

    print("Kafka password hashing worker started...")
    batch = []
    last_report = time.time()

    while True:
        msg = consumer.poll(1.0)

        if msg is None:
            continue

        if msg.error():
            print("Kafka error:", msg.error())
            continue

        consume_timestamps.append(time.time())
        total_consumed += 1
        batch.append(msg)

        if len(batch) >= BATCH_SIZE:
            try:
                process_batch(batch)
                consumer.commit()  # commit batch
                batch.clear()
            except Exception as e:
                print("Batch failed:", e)

        if time.time() - last_report >= REPORT_INTERVAL:
            report_metrics()
            last_report = time.time()


if __name__ == "__main__":
    run()
