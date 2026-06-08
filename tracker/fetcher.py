import requests
from datetime import date
from .models import StatusSnapshot

API_BASE = "https://info.midpass.ru/api/request/"

PASSPORT_STAGES = [
    {"id": 1, "name": "Принят в МФЦ / ОВМ"},
    {"id": 2, "name": "Передан в подразделение МВД"},
    {"id": 3, "name": "Проверка документов"},
    {"id": 4, "name": "Изготовление паспорта"},
    {"id": 5, "name": "Готов к выдаче"},
    {"id": 6, "name": "Выдан"},
    {"id": 7, "name": "Документы в обработке"},
]


def fetch_and_save(uid):
    uid = uid.strip()
    try:
        resp = requests.get(API_BASE + uid, timeout=15)
        resp.raise_for_status()
        data = resp.json()
    except Exception as e:
        return None, str(e)

    ps = data.get("passportStatus") or {}
    ins = data.get("internalStatus") or {}

    reception_date = None
    rd = data.get("receptionDate")
    if rd:
        try:
            reception_date = date.fromisoformat(rd)
        except ValueError:
            pass

    snap = StatusSnapshot.objects.create(
        uid=data.get("uid", uid),
        reception_date=reception_date,
        passport_status_id=ps.get("id"),
        passport_status_name=ps.get("name", ""),
        passport_status_color=ps.get("color", ""),
        internal_status_name=ins.get("name", ""),
        internal_status_percent=ins.get("percent"),
        raw_json=data,
    )
    return snap, None
