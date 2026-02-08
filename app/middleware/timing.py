import time
from fastapi import Request

async def timing_middleware(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    duration = (time.perf_counter() - start) * 1000

    print(f"{request.method} {request.url.path} - {duration:.2f} ms")
    return response
