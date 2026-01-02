from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import sqlite3
from datetime import datetime, timedelta

router = APIRouter()
DB_FILE = "db.sqlite"
PING_TIMEOUT = timedelta(minutes=10)

# --- Modele ---
class DeviceEvent(BaseModel):
    id: str
    button: int
    battery: int

class NewDevice(BaseModel):
    id: str
    location: str
    battery: int = 100
    button: int = 0

# --- Init DB ---
def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS devices (
            id TEXT PRIMARY KEY,
            button INTEGER,
            battery INTEGER,
            last_event TEXT,
            online INTEGER,
            location TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

# --- Eveniment device ---
@router.post("/event")
async def add_event(event: DeviceEvent):
    now = datetime.utcnow().isoformat()
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        INSERT OR REPLACE INTO devices (id, button, battery, last_event, online, location)
        VALUES (?, ?, ?, ?, 1, COALESCE((SELECT location FROM devices WHERE id=?),'Unknown'))
    """, (event.id, event.button, event.battery, now, event.id))
    conn.commit()
    conn.close()
    return {"detail": f"Eveniment trimis pentru device {event.id}"}

# --- Adaugare device ---
@router.post("/add")
async def add_device(device: NewDevice):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        INSERT OR IGNORE INTO devices (id, button, battery, last_event, online, location)
        VALUES (?, ?, ?, ?, 0, ?)
    """, (device.id, device.button, device.battery, datetime.utcnow().isoformat(), device.location))
    conn.commit()
    conn.close()
    return {"detail": f"Device {device.id} adaugat la locatie {device.location}"}

# --- Sterge device ---
@router.delete("/delete/{device_id}")
async def delete_device(device_id: str):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("DELETE FROM devices WHERE id=?", (device_id,))
    if c.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Device inexistent")
    conn.commit()
    conn.close()
    return {"detail": f"Device {device_id} sters"}

# --- Lista device-uri ---
@router.get("/devices")
async def get_devices():
    now = datetime.utcnow()
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT id, button, battery, last_event, location FROM devices")
    rows = c.fetchall()
    devices = {}
    for r in rows:
        last_event = datetime.fromisoformat(r[3])
        online = (now - last_event) < PING_TIMEOUT
        devices[r[0]] = {
            "button": r[1],
            "battery": r[2],
            "last_event": r[3],
            "online": online,
            "location": r[4]
        }
    conn.close()
    return devices

# --- Rezolva alarma ---
@router.post("/resolve/{device_id}")
async def resolve_alarm(device_id: str):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("UPDATE devices SET button=0 WHERE id=?", (device_id,))
    if c.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Device inexistent")
    conn.commit()
    conn.close()
    return {"detail": f"Alarma pentru {device_id} a fost rezolvată"}
