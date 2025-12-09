import json
import os
import time
import uuid
import random
from datetime import datetime

import redis

REDIS_HOST = os.environ.get("REDIS_HOST", "localhost")
REDIS_PORT = int(os.environ.get("REDIS_PORT", "6379"))
CHANNEL = "library_incidents"

r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0)

SENSORS = [
    ("Читальный зал", "датчик дыма"),
    ("Книгохранилище", "датчик температуры"),
    ("Холл", "датчик движения"),
]

EVENT_TYPES = [
    ("дым", "high"),
    ("повышенная_температура", "medium"),
    ("движение_ночью", "low"),
]


def publish_incident(location: str, sensor_name: str, event_type: str, severity: str):
    incident = {
        "id": str(uuid.uuid4()),
        "source": "automatic",
        "organization_type": "library",
        "location": location,
        "sensor": sensor_name,
        "type": event_type,
        "severity": severity,
        "timestamp": datetime.utcnow().isoformat(),
    }

    r.publish(CHANNEL, json.dumps(incident, ensure_ascii=False))
    print(f"[AUTO] Отправлен инцидент: {incident}", flush=True)


def simulate_automatic_system():
    print("Автоматическая система оповещения запущена.", flush=True)
    while True:
        time.sleep(random.randint(5, 15))

        location, sensor_name = random.choice(SENSORS)
        event_type, severity = random.choice(EVENT_TYPES)
        publish_incident(location, sensor_name, event_type, severity)


if __name__ == "__main__":
    simulate_automatic_system()