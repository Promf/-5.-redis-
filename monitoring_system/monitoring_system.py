import json
import os
from datetime import datetime

import redis

REDIS_HOST = os.environ.get("REDIS_HOST", "localhost")
REDIS_PORT = int(os.environ.get("REDIS_PORT", "6379"))
CHANNEL = "library_incidents"

r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0)


def format_incident(incident: dict) -> str:
    ts = incident.get("timestamp")
    try:
        dt = datetime.fromisoformat(ts)
        ts_human = dt.strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        ts_human = ts

    src = incident.get("source", "?")
    loc = incident.get("location", "?")
    itype = incident.get("type", "?")
    sev = incident.get("severity", "?")
    desc = incident.get("description", "")
    sensor = incident.get("sensor", "")

    base = f"[{ts_human}] source={src}, severity={sev}, location={loc}, type={itype}"
    if sensor:
        base += f", sensor={sensor}"
    if desc:
        base += f", description={desc}"
    return base


def monitoring_loop():
    print("Система мониторинга запущена. Ожидание инцидентов...\n", flush=True)

    pubsub = r.pubsub()
    pubsub.subscribe(CHANNEL)

    for message in pubsub.listen():
        if message["type"] != "message":
            continue

        raw_data = message["data"]
        try:
            if isinstance(raw_data, bytes):
                raw_data = raw_data.decode("utf-8")
            incident = json.loads(raw_data)
        except Exception as e:
            print(f"[MONITOR] Ошибка парсинга сообщения: {e}, raw={raw_data!r}", flush=True)
            continue

        print("[MONITOR]", format_incident(incident), flush=True)


if __name__ == "__main__":
    monitoring_loop()