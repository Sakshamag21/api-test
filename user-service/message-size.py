import json

data = {"user_id": 123, "password": "mypwd"}
payload = json.dumps(data)
size_bytes = len(payload.encode("utf-8"))

print(f"Message size: {size_bytes} bytes")
