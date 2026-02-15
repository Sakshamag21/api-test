# Asynchronous Text Summarization System

## Overview

This project implements a scalable, event-driven text summarization system using:

- FastAPI (API layer)
- MySQL (strong consistency storage)
- Kafka (asynchronous messaging)
- Cassandra (high-throughput result storage)
- Sentence Transformers (`all-mpnet-base-v2`) for batch inference

The system is designed to demonstrate backend architecture principles including:
- Strong consistency for user registration
- Asynchronous job processing
- Batched model inference
- Horizontal scalability
- Partition-aware data modeling

---

# Architecture

## User Registration Flow

1. Load test sends `POST /register` to User Service.
2. User Service attempts direct insertion into MySQL.
   - Email column is **UNIQUE** and indexed.
3. If insertion succeeds → `201 Created`
4. If duplicate email → `409 Conflict`
5. If DB error → `500 Internal Server Error`

### Design Decisions

- No pre-check query (avoids race conditions).
- MySQL unique constraint guarantees correctness.
- Strong consistency preserved.
- Single DB round trip for optimal performance.

![alt text](image.png)
---



## Summarization Flow

Each registered user is allowed **5 text summarizations**.

### Request Path

1. Load test calls `POST /summarize`.
2. Summarization service:
   - Validates user eligibility.
   - Checks quota.
3. If allowed:
   - Increments quota counter.
   - Publishes summarization request to Kafka.
   - Returns request ID immediately.

The API is non-blocking and asynchronous.

---

## Model Processing

1. Model Service consumes summarization requests from Kafka.
2. Requests are batched in groups of **64**.
3. Model (`all-mpnet-base-v2`) processes each batch in ~3.6 seconds.
4. After processing:
   - Results are written to Cassandra.
   - Each entry is stored with status and summarized text.

### Throughput

- 64 requests / 3.6 seconds  
- ≈ 17–18 requests per second per consumer  
- Horizontal scaling achieved via Kafka consumer groups

---

## Result Retrieval

1. Client polls using request ID.
2. Polling interval: 10 seconds.
3. Service queries Cassandra by ID.
4. If status = COMPLETED → returns summary.
5. If status = PENDING → returns 202.

---

# Database Design

## MySQL

- Stores user data.
- Email is UNIQUE and indexed.
- Strong consistency required for user registration and quota.

## Cassandra

Partitioned on request ID.

Optimized for:
- High write throughput
- Fast key-based lookup
- Asynchronous result storage

---

# System Characteristics

- Strong consistency for user registration
- Asynchronous heavy compute pipeline
- Batch-based model inference
- Horizontally scalable Kafka consumers
- High write throughput with Cassandra
- Measured registration RPS ≈ 127 (environment dependent)

---

# Scalability Considerations

- API layer is stateless → horizontally scalable
- Kafka partitions enable parallel consumers
- Model service scales via consumer groups
- Cassandra optimized for write-heavy workloads

---

# Future Improvements

- Transactional outbox pattern for stronger DB-Kafka atomicity
- WebSocket-based result delivery instead of polling
- Dead letter queue for failed Kafka messages
- Rate limiting and backpressure control

---

# Tech Stack

- Python
- FastAPI
- MySQL
- Apache Kafka
- Cassandra
- Sentence Transformers
- Docker (for containerization)

---