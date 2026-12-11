"""Простые структуры данных, которыми обмениваются модули системы."""
from dataclasses import dataclass


@dataclass
class Detection:
    """Одно срабатывание модели (звук или изображение)."""
    file: str            # имя исходного файла
    kind: str            # "audio" | "image"
    label: str           # название класса, предсказанного моделью
    category: str        # "fauna" | "threat" | "other" | "empty"
    score: float         # уверенность модели, 0..1
    offset_s: float = 0.0  # для аудио: начало окна в секундах


@dataclass
class Alert:
    """Оповещение о критическом событии."""
    level: str           # "warning" | "critical"
    rule: str            # идентификатор правила, например "threat_audio"
    message: str         # текст для человека
    file: str | None = None
