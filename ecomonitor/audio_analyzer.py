"""Анализ звуковой среды предобученной моделью Audio Spectrogram Transformer."""
from pathlib import Path

from .models import Detection
from .taxonomy import categorize_audio_label

AUDIO_MODEL = "MIT/ast-finetuned-audioset-10-10-0.4593"
TARGET_SR = 16_000  # частота дискретизации, на которой обучена AST


class AudioAnalyzer:
    """Режет запись на окна и классифицирует каждое окно (527 классов AudioSet)."""

    def __init__(self, model_name: str = AUDIO_MODEL, device: int = -1,
                 window_s: int = 10, min_score: float = 0.10):
        from transformers import pipeline  # импорт здесь: тяжёлая зависимость
        self.clf = pipeline("audio-classification", model=model_name, device=device)
        self.window_s = window_s
        self.min_score = min_score

    def analyze(self, path: Path) -> list[Detection]:
        import librosa
        y, sr = librosa.load(str(path), sr=TARGET_SR, mono=True)
        win = self.window_s * sr
        detections: list[Detection] = []
        for start in range(0, len(y), win):
            chunk = y[start:start + win]
            if len(chunk) < sr:          # хвост короче секунды пропускаем
                break
            preds = self.clf({"raw": chunk, "sampling_rate": sr}, top_k=5)
            for p in preds:
                if p["score"] < self.min_score:
                    continue
                detections.append(Detection(
                    file=path.name, kind="audio", label=p["label"],
                    category=categorize_audio_label(p["label"]),
                    score=float(p["score"]), offset_s=start / sr))
        return detections
