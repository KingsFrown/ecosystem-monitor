"""Заглушки моделей для запуска демо без загрузки весов (флаг --mock).

Поведение определяется именем файла, чтобы демо было воспроизводимым.
"""
import random
from pathlib import Path

from .models import Detection

BIRDS = ["Bird vocalization, bird call, bird song", "Owl", "Frog", "Crow",
         "Cricket", "Chirp, tweet", "Cuckoo"]


class MockAudioAnalyzer:
    def analyze(self, path: Path) -> list[Detection]:
        rng = random.Random(path.name)
        name = path.name.lower()
        n_species = 1 if "quiet" in name else rng.randint(4, 6)
        dets = [Detection(path.name, "audio", lbl, "fauna", rng.uniform(0.3, 0.8), 0.0)
                for lbl in rng.sample(BIRDS, n_species)]
        if "chainsaw" in name:
            dets.append(Detection(path.name, "audio", "Chainsaw", "threat", 0.72, 20.0))
        return dets


class MockImageAnalyzer:
    def analyze(self, path: Path, label_set: str = "camera_trap") -> list[Detection]:
        name = path.name.lower()
        if label_set == "satellite":
            lbl, cat = (("satellite image of a clear-cut deforested area", "threat")
                        if "clearcut" in name else ("satellite image of dense green forest", "other"))
        elif "person" in name:
            lbl, cat = "person", "threat"
        else:
            lbl, cat = "deer", "fauna"
        return [Detection(path.name, "image", lbl, cat, 0.85)]


def mock_weather(ts: str) -> dict:
    return {"ts": ts, "temp": 31.0, "humidity": 20.0, "wind": 7.0, "pm25": 48.0, "pm10": 60.0}
