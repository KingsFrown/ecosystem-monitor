"""Создаёт синтетические аудио/изображения для демонстрации (--mock режим)."""
import wave
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path("data")
SR = 16_000
rng = np.random.default_rng(0)


def write_wav(path: Path, seconds: int = 30, buzz: bool = False) -> None:
    t = np.linspace(0, seconds, SR * seconds, endpoint=False)
    sig = 0.02 * rng.standard_normal(t.size)                       # фоновый шум
    for _ in range(12):                                            # «птичьи» щебеты
        s = int(rng.uniform(0, seconds - 1) * SR)
        tt = t[:SR // 3]
        sig[s:s + tt.size] += 0.3 * np.sin(2 * np.pi * rng.uniform(2000, 5000) * tt) * np.hanning(tt.size)
    if buzz:                                                       # «пила»: пилообразный сигнал
        sig += 0.3 * ((t * 120) % 1 - 0.5)
    pcm = (np.clip(sig, -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())


def write_img(path: Path, color: tuple) -> None:
    arr = np.clip(np.array(color) + rng.normal(0, 20, (224, 224, 3)), 0, 255).astype("uint8")
    Image.fromarray(arr).save(path)


(ROOT / "audio").mkdir(parents=True, exist_ok=True)
for i, name in enumerate(["forest", "forest", "forest", "forest", "quiet", "chainsaw"]):
    write_wav(ROOT / "audio" / f"{name}_20261201_{6 + i:02d}0000_{i}.wav", buzz=name == "chainsaw")
for name, color, sub in [("deer_20261201_060000.png", (90, 70, 40), "camera_trap"),
                         ("person_20261201_070000.png", (60, 60, 90), "camera_trap"),
                         ("forest_20261201_080000.png", (30, 110, 40), "satellite"),
                         ("clearcut_20261201_090000.png", (150, 120, 80), "satellite")]:
    (ROOT / "images" / sub).mkdir(parents=True, exist_ok=True)
    write_img(ROOT / "images" / sub / name, color)
print("Демо-данные созданы в ./data")
