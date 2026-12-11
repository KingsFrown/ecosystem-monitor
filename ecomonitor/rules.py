"""Правила выявления аномалий и критических событий.

Функции чистые (без БД и сети) — поэтому легко тестируются.
"""
from statistics import mean, pstdev

from .models import Alert, Detection

THREAT_AUDIO_MIN = 0.25   # порог уверенности для угроз по звуку
THREAT_IMAGE_MIN = 0.40   # порог уверенности для угроз по изображению
PM25_WARN, PM25_CRIT = 35.0, 75.0   # мкг/м³ (ориентиры ВОЗ/ЕС)


def check_threats(dets: list[Detection]) -> list[Alert]:
    """Выстрелы, бензопилы, люди/техника на фотоловушке, пожар, вырубка."""
    alerts, seen = [], set()
    for d in dets:
        limit = THREAT_AUDIO_MIN if d.kind == "audio" else THREAT_IMAGE_MIN
        if d.category != "threat" or d.score < limit or d.label in seen:
            continue
        seen.add(d.label)  # одно оповещение на тип угрозы в файле
        where = f" (≈{d.offset_s:.0f} с)" if d.kind == "audio" else ""
        alerts.append(Alert("critical", f"threat_{d.kind}",
                            f"Обнаружено: «{d.label}», уверенность {d.score:.0%}{where}", d.file))
    return alerts


def check_richness_drop(history: list[int], current: int, file: str,
                        ratio: float = 0.5, min_history: int = 3) -> list[Alert]:
    """Резкое падение числа видов относительно среднего по истории."""
    if len(history) < min_history:
        return []
    base = mean(history)
    if base >= 2 and current < ratio * base:
        return [Alert("warning", "species_drop",
                      f"Число обнаруженных видов упало до {current} при норме ≈{base:.1f}", file)]
    return []


def zscore(value: float, history: list[float]) -> float:
    """Отклонение от среднего в единицах стандартного отклонения."""
    sd = pstdev(history) if len(history) > 1 else 0.0
    return 0.0 if sd == 0 else (value - mean(history)) / sd


def check_weather(w: dict, temp_history: list[float]) -> list[Alert]:
    """Загрязнение воздуха, температурная аномалия, риск пожара."""
    alerts = []
    pm = w.get("pm25")
    if pm is not None and pm >= PM25_WARN:
        level = "critical" if pm >= PM25_CRIT else "warning"
        alerts.append(Alert(level, "air_quality", f"PM2.5 = {pm:.0f} мкг/м³ — превышение нормы"))
    if len(temp_history) >= 10 and abs(zscore(w["temp"], temp_history)) > 3:
        alerts.append(Alert("warning", "temp_anomaly",
                            f"Аномальная температура {w['temp']:.1f} °C (|z|>3 к истории)"))
    if w["temp"] >= 30 and w["humidity"] <= 25 and w["wind"] >= 5:
        alerts.append(Alert("warning", "fire_risk",
                            "Жарко, сухо и ветрено — повышенная пожарная опасность"))
    return alerts
