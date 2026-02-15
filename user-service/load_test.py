import asyncio
import time
import httpx
import random
import string

API_URL = "http://3.110.92.25:8000/users/"
TOTAL_REQUESTS = 2000
CONCURRENCY = 25  # number of parallel requests


def random_string(length=8):
    return ''.join(random.choices(string.ascii_lowercase, k=length))


async def create_user(client, i):
    payload = {
        "name": f"user_{i}",
        "email": f"user_{i}_{random_string()}@test.com",
        "password": "Password123!"
    }
    response = await client.post(API_URL, json=payload)
    print(response)
    return response.status_code


async def run_test():
    limits = httpx.Limits(max_connections=CONCURRENCY)
    timeout = httpx.Timeout(10.0)

    async with httpx.AsyncClient(limits=limits, timeout=timeout) as client:
        tasks = []
        start_time = time.perf_counter()

        for i in range(TOTAL_REQUESTS):
            tasks.append(create_user(client, i))

            # batch control to avoid memory explosion
            if len(tasks) >= CONCURRENCY:
                await asyncio.gather(*tasks)
                tasks.clear()

        if tasks:
            await asyncio.gather(*tasks)

        end_time = time.perf_counter()

    total_time = end_time - start_time
    rps = TOTAL_REQUESTS / total_time

    print("====== Load Test Results ======")
    print(f"Total requests : {TOTAL_REQUESTS}")
    print(f"Concurrency    : {CONCURRENCY}")
    print(f"Total time     : {total_time:.2f} seconds")
    print(f"RPS            : {rps:.2f}")


if __name__ == "__main__":
    asyncio.run(run_test())
