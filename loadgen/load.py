import os
import random
import time

import httpx

BASE = os.getenv("TARGET", "http://gateway:8000")
RPS = float(os.getenv("RPS", "5"))

with httpx.Client(timeout=10.0) as c:
    while True:
        item = random.randint(1, 100)  
        try:
            c.get(f"{BASE}/api/orders/{item}")
        except httpx.HTTPError:
            pass
        time.sleep(1.0 / RPS)