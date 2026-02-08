from fastapi import FastAPI
from app.routers import users
from app.kafka_producer import flush_producer
from app.middleware.timing import timing_middleware

app = FastAPI(title="User API")

app.middleware("http")(timing_middleware)
app.include_router(users.router)


@app.on_event("shutdown")
def shutdown_event():
    # flush any remaining Kafka messages before server stops
    flush_producer()