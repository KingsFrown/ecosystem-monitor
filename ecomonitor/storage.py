"""Хранилище на SQLite: наблюдения, погода, оповещения."""
import sqlite3
from pathlib import Path

from .models import Alert, Detection

SCHEMA = """
CREATE TABLE IF NOT EXISTS recordings(
    file TEXT PRIMARY KEY, kind TEXT, ts TEXT, richness INTEGER, n_threats INTEGER);
CREATE TABLE IF NOT EXISTS detections(
    id INTEGER PRIMARY KEY, file TEXT, kind TEXT, ts TEXT, label TEXT,
    category TEXT, score REAL, offset_s REAL);
CREATE TABLE IF NOT EXISTS weather(
    ts TEXT PRIMARY KEY, temp REAL, humidity REAL, wind REAL, pm25 REAL, pm10 REAL);
CREATE TABLE IF NOT EXISTS alerts(
    id INTEGER PRIMARY KEY, ts TEXT, level TEXT, rule TEXT, message TEXT, file TEXT);
"""


class Storage:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(path)
        self.conn.executescript(SCHEMA)

    def is_processed(self, file: str) -> bool:
        return self.conn.execute("SELECT 1 FROM recordings WHERE file=?", (file,)).fetchone() is not None

    def save_recording(self, file: str, kind: str, ts: str, dets: list[Detection]):
        """Сохраняет запись и её детекции; richness = число разных видов фауны."""
        richness = len({d.label for d in dets if d.category == "fauna"})
        n_threats = sum(d.category == "threat" for d in dets)
        self.conn.execute("INSERT OR REPLACE INTO recordings VALUES(?,?,?,?,?)",
                          (file, kind, ts, richness, n_threats))
        self.conn.executemany(
            "INSERT INTO detections(file,kind,ts,label,category,score,offset_s) VALUES(?,?,?,?,?,?,?)",
            [(d.file, d.kind, ts, d.label, d.category, d.score, d.offset_s) for d in dets])
        self.conn.commit()
        return richness

    def recent_richness(self, kind: str, limit: int = 10) -> list[int]:
        rows = self.conn.execute(
            "SELECT richness FROM recordings WHERE kind=? ORDER BY ts DESC LIMIT ?", (kind, limit))
        return [r[0] for r in rows]

    def save_weather(self, w: dict):
        self.conn.execute("INSERT OR REPLACE INTO weather VALUES(?,?,?,?,?,?)",
                          (w["ts"], w["temp"], w["humidity"], w["wind"], w["pm25"], w["pm10"]))
        self.conn.commit()

    def recent_temps(self, limit: int = 100) -> list[float]:
        rows = self.conn.execute("SELECT temp FROM weather ORDER BY ts DESC LIMIT ?", (limit,))
        return [r[0] for r in rows if r[0] is not None]

    def save_alert(self, ts: str, a: Alert):
        self.conn.execute("INSERT INTO alerts(ts,level,rule,message,file) VALUES(?,?,?,?,?)",
                          (ts, a.level, a.rule, a.message, a.file))
        self.conn.commit()
