from __future__ import annotations
import json
from contextlib import contextmanager
import sqlite3
import time
from pathlib import Path
from pydantic import BaseModel, Field

DEFAULTS = {"cpu": 85, "memory": 90, "disk": 90, "temperature": 80}

class Thresholds(BaseModel):
    cpu: float = Field(default=85, ge=1, le=100)
    memory: float = Field(default=90, ge=1, le=100)
    disk: float = Field(default=90, ge=1, le=100)
    temperature: float = Field(default=80, ge=1, le=120)

class HistoryPoint(BaseModel):
    timestamp: float
    cpu: float
    memory: float
    disk: float | None
    temperature: float | None

class Event(BaseModel):
    id: int
    timestamp: float
    key: str
    message: str
    active: bool

class HistoryStore:
    def __init__(self, path: Path):
        self.path = path

    @contextmanager
    def connect(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()

    def initialize(self):
        with self.connect() as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS settings (id INTEGER PRIMARY KEY, value TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS samples (timestamp REAL PRIMARY KEY, cpu REAL NOT NULL,
                memory REAL NOT NULL, disk REAL, temperature REAL);
            CREATE TABLE IF NOT EXISTS alert_state (key TEXT PRIMARY KEY, active INTEGER NOT NULL);
            CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL NOT NULL, key TEXT NOT NULL, message TEXT NOT NULL, active INTEGER NOT NULL);
            """)

    def thresholds(self) -> Thresholds:
        with self.connect() as db:
            row = db.execute("SELECT value FROM settings WHERE id=1").fetchone()
        return Thresholds.model_validate(json.loads(row["value"])) if row else Thresholds()

    def set_thresholds(self, value: Thresholds):
        with self.connect() as db:
            db.execute("INSERT OR REPLACE INTO settings VALUES (1, ?)", (value.model_dump_json(),))

    def record(self, snapshot: dict):
        ts = snapshot["timestamp"]
        disk = max((d["percent"] for d in snapshot["disks"]), default=None)
        sample = {"timestamp": ts, "cpu": snapshot["cpu"]["percent"],
                  "memory": snapshot["memory"]["percent"], "disk": disk,
                  "temperature": snapshot["cpu"]["temperature"]}
        thresholds = self.thresholds().model_dump()
        labels = {"cpu": "CPU usage", "memory": "Memory usage", "disk": "Disk usage",
                  "temperature": "CPU temperature"}
        with self.connect() as db:
            db.execute("INSERT OR REPLACE INTO samples VALUES (:timestamp,:cpu,:memory,:disk,:temperature)", sample)
            for key in labels:
                value = sample[key]
                if value is None:
                    continue
                active = value >= thresholds[key]
                previous = db.execute("SELECT active FROM alert_state WHERE key=?", (key,)).fetchone()
                was_active = bool(previous["active"]) if previous else False
                if active != was_active:
                    unit = "°C" if key == "temperature" else "%"
                    message = f"{labels[key]} {'above threshold' if active else 'returned below threshold'} ({value:.1f}{unit})"
                    db.execute("INSERT INTO events(timestamp,key,message,active) VALUES (?,?,?,?)",
                               (ts, key, message, int(active)))
                db.execute("INSERT OR REPLACE INTO alert_state VALUES (?,?)", (key, int(active)))
            db.execute("DELETE FROM samples WHERE timestamp < ?", (ts - 7 * 86400,))
            db.execute("DELETE FROM events WHERE id NOT IN (SELECT id FROM events ORDER BY id DESC LIMIT 500)")

    def record_containers(self, inventory: dict, timestamp: float):
        if not inventory["available"]:
            return
        with self.connect() as db:
            for container in inventory["containers"]:
                name = container["name"]
                state = container["state"]
                key = "container:" + container["id"]
                previous = db.execute("SELECT active FROM alert_state WHERE key=?", (key,)).fetchone()
                stopped = state not in ("running", "paused", "restarting")
                if previous is not None and bool(previous["active"]) != stopped:
                    message = f"Container {name} " + ("stopped" if stopped else "started")
                    db.execute("INSERT INTO events(timestamp,key,message,active) VALUES (?,?,?,?)",
                               (timestamp, key, message, int(stopped)))
                db.execute("INSERT OR REPLACE INTO alert_state VALUES (?,?)", (key, int(stopped)))
                health_key = "health:" + container["id"]
                status = container.get("status", "").lower()
                if "(healthy)" in status or "(unhealthy)" in status:
                    unhealthy = "(unhealthy)" in status
                    prior = db.execute("SELECT active FROM alert_state WHERE key=?", (health_key,)).fetchone()
                    if (unhealthy and prior is None) or (prior is not None and bool(prior["active"]) != unhealthy):
                        message = f"Container {name} health " + ("failed" if unhealthy else "recovered")
                        db.execute("INSERT INTO events(timestamp,key,message,active) VALUES (?,?,?,?)",
                                   (timestamp, health_key, message, int(unhealthy)))
                    db.execute("INSERT OR REPLACE INTO alert_state VALUES (?,?)", (health_key, int(unhealthy)))
            db.execute("DELETE FROM events WHERE id NOT IN (SELECT id FROM events ORDER BY id DESC LIMIT 500)")

    def history(self, seconds: int) -> list[HistoryPoint]:
        with self.connect() as db:
            rows = db.execute("SELECT * FROM samples WHERE timestamp >= ? ORDER BY timestamp",
                              (time.time() - seconds,)).fetchall()
        return [HistoryPoint.model_validate(dict(row)) for row in rows]

    def events(self) -> list[Event]:
        with self.connect() as db:
            rows = db.execute("SELECT * FROM events ORDER BY id DESC LIMIT 500").fetchall()
        return [Event.model_validate(dict(row)) for row in rows]
