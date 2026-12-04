"""Generate a sample access.log for the parser exercise.
Format: <ip> - - [<dd/Mon/yyyy:HH:MM:SS +0530>] "<METHOD> <path> HTTP/1.1" <status> <bytes> <response_ms>
"""
import random
from datetime import datetime, timedelta

random.seed(42)
ips = [f"10.0.{random.randint(0, 3)}.{random.randint(1, 40)}" for _ in range(60)]
paths = ["/api/login", "/api/orders", "/api/reports", "/api/patients", "/health", "/static/app.js"]
methods = ["GET", "GET", "GET", "POST", "PUT"]
start = datetime(2026, 12, 1, 10, 0, 0)

with open("access.log", "w") as f:
    for i in range(20000):
        ts = start + timedelta(seconds=i * 0.3 + random.random())
        status = random.choices([200, 201, 301, 404, 500, 502, 503], weights=[70, 5, 3, 8, 6, 4, 4])[0]
        path = random.choice(paths)
        ms = int(random.expovariate(1 / (900 if path == "/api/reports" else 120)))
        f.write(
            f'{random.choice(ips)} - - [{ts.strftime("%d/%b/%Y:%H:%M:%S")} +0530] '
            f'"{random.choice(methods)} {path} HTTP/1.1" {status} {random.randint(200, 9000)} {ms}\n'
        )
print("wrote access.log (20,000 lines)")
