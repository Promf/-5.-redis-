import json
import os
import uuid
from datetime import datetime

import redis

REDIS_HOST = os.environ.get("REDIS_HOST", "localhost")
REDIS_PORT = int(os.environ.get("REDIS_PORT", "6379"))
CHANNEL = "library_incidents"

r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0)


def publish_manual_incident(location: str, incident_type: str, severity: str, description: str):
    incident = {
        "id": str(uuid.uuid4()),
        "source": "manual",
        "organization_type": "library",
        "location": location,
        "type": incident_type,
        "severity": severity,
        "description": description,
        "timestamp": datetime.utcnow().isoformat(),
    }

    r.publish(CHANNEL, json.dumps(incident, ensure_ascii=False))
    print(f"[MANUAL] Отправлен инцидент: {incident}", flush=True)


def manual_input_loop():
    print("Ручная система оповещения запущена.", flush=True)
    print("Для выхода введите пустой тип инцидента.\n", flush=True)

    while True:
        try:
            location = input("Локация (например, 'Читальный зал'): ").strip()
            if not location:
                location = "Не указано"

            incident_type = input("Тип инцидента (например, 'подозрительное_поведение', 'кража_книги'): ").strip()
            if not incident_type:
                print("Тип инцидента пустой — выходим из ручной системы.")
                break

            severity = input("Важность (low/medium/high, по умолчанию medium): ").strip().lower()
            if severity not in ("low", "medium", "high"):
                severity = "medium"

            description = input("Краткое описание: ").strip()

            publish_manual_incident(location, incident_type, severity, description)
            print("---\n", flush=True)
        except EOFError:
            # если stdin закрыт (например, контейнер без -it)
            break


if __name__ == "__main__":
    manual_input_loop()