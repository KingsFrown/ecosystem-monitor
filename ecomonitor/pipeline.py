"""Конвейер: новые файлы -> модели -> БД -> правила -> оповещения.

Запуск:  python -m ecomonitor.pipeline --mock      (без загрузки моделей)
         python -m ecomonitor.pipeline             (с реальными моделями)
"""
import argparse
import re
from datetime import datetime, timezone
from pathlib import Path

from . import alerts, rules
from .storage import Storage

AUDIO_EXT = {".wav", ".mp3", ".flac", ".ogg"}
IMAGE_EXT = {".jpg", ".jpeg", ".png"}


def parse_timestamp(path: Path) -> str:
    """Время съёмки: из имени вида YYYYMMDD_HHMMSS, иначе время изменения файла."""
    m = re.search(r"(\d{8})_(\d{6})", path.name)
    if m:
        return datetime.strptime("".join(m.groups()), "%Y%m%d%H%M%S").isoformat(timespec="seconds")
    return datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).replace(tzinfo=None).isoformat(timespec="seconds")


def process_file(db: Storage, path: Path, kind: str, analyze) -> None:
    """Общая логика для аудио и изображений."""
    if db.is_processed(path.name):
        return
    ts = parse_timestamp(path)
    dets = analyze(path)
    history = db.recent_richness(kind)            # берём ДО сохранения текущей записи
    richness = db.save_recording(path.name, kind, ts, dets)
    found = rules.check_threats(dets)
    if kind == "audio":                           # для кадров «число видов» малоинформативно
        found += rules.check_richness_drop(history, richness, path.name)
    alerts.dispatch(db, ts, found)
    print(f"[{kind}] {path.name}: видов={richness}, детекций={len(dets)}")


def main() -> None:
    ap = argparse.ArgumentParser(description="EcoMonitor pipeline")
    ap.add_argument("--data", type=Path, default=Path("data"))
    ap.add_argument("--db", type=Path, default=Path("data/ecomonitor.db"))
    ap.add_argument("--lat", type=float, default=55.75, help="широта станции")
    ap.add_argument("--lon", type=float, default=37.62, help="долгота станции")
    ap.add_argument("--mock", action="store_true", help="заглушки вместо ML-моделей")
    args = ap.parse_args()

    db = Storage(args.db)
    now = datetime.now().isoformat(timespec="seconds")

    # 1. Модели (тяжёлые импорты — только если реально нужны)
    if args.mock:
        from .mock import MockAudioAnalyzer, MockImageAnalyzer, mock_weather
        audio, image = MockAudioAnalyzer(), MockImageAnalyzer()
        weather = mock_weather(now)
    else:
        from .audio_analyzer import AudioAnalyzer
        from .image_analyzer import ImageAnalyzer
        from .weather import fetch_current
        audio, image = AudioAnalyzer(), ImageAnalyzer()
        weather = fetch_current(args.lat, args.lon)

    # 2. Погода и качество воздуха
    if weather:
        history = db.recent_temps()
        db.save_weather(weather)
        alerts.dispatch(db, weather["ts"], rules.check_weather(weather, history))

    # 3. Аудио (по возрастанию времени, чтобы «история» шла в правильном порядке)
    audio_files = sorted((f for f in (args.data / "audio").glob("*") if f.suffix.lower() in AUDIO_EXT),
                         key=parse_timestamp)
    for f in audio_files:
        process_file(db, f, "audio", audio.analyze)

    # 4. Изображения: имя подпапки (camera_trap / satellite) выбирает набор классов
    for sub in ("camera_trap", "satellite"):
        for f in sorted((args.data / "images" / sub).glob("*")):
            if f.suffix.lower() in IMAGE_EXT:
                process_file(db, f, "image", lambda p, s=sub: image.analyze(p, s))


if __name__ == "__main__":
    main()
