"""Анализ изображений (фотоловушки, спутник) моделью CLIP в режиме zero-shot."""
from pathlib import Path

from .models import Detection
from .taxonomy import IMAGE_LABEL_SETS

IMAGE_MODEL = "openai/clip-vit-base-patch32"


class ImageAnalyzer:
    """CLIP сопоставляет картинку с текстовыми описаниями классов.

    Преимущество: набор классов меняется без переобучения —
    достаточно поправить IMAGE_LABEL_SETS.
    """

    def __init__(self, model_name: str = IMAGE_MODEL, device: int = -1,
                 min_score: float = 0.20):
        from transformers import pipeline
        self.clf = pipeline("zero-shot-image-classification",
                            model=model_name, device=device)
        self.min_score = min_score

    def analyze(self, path: Path, label_set: str = "camera_trap") -> list[Detection]:
        from PIL import Image
        labels = IMAGE_LABEL_SETS[label_set]
        img = Image.open(path).convert("RGB")
        preds = self.clf(img, candidate_labels=list(labels))
        return [
            Detection(file=path.name, kind="image",
                      label=p["label"].replace("a photo of ", ""),
                      category=labels[p["label"]], score=float(p["score"]))
            for p in preds if p["score"] >= self.min_score
        ]
