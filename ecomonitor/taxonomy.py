"""Таксономия: как превращаем метки моделей в экологические категории.

* Аудио: AST обучен на AudioSet (527 классов) -> фильтруем по ключевым словам.
* Изображения: CLIP работает в режиме zero-shot, поэтому список классов
  (текстовых описаний) мы задаём сами и можем менять без дообучения.
"""

# Подстроки меток AudioSet, означающие присутствие дикой фауны
FAUNA_KEYWORDS = (
    "bird", "owl", "frog", "croak", "insect", "cricket", "crow", "chirp",
    "tweet", "cuckoo", "duck", "goose", "wild animals", "howl", "roar",
    "cattle", "squawk", "hoot", "caw",
)
# Подстроки меток, означающие антропогенную угрозу
THREAT_KEYWORDS = (
    "chainsaw", "sawing", "gunshot", "gunfire", "machine gun", "explosion",
    "engine", "motorcycle", "fire", "helicopter",
)

# Наборы текстовых классов для CLIP: описание -> категория
IMAGE_LABEL_SETS = {
    # фотоловушки: животные, люди, техника
    "camera_trap": {
        "a photo of a deer": "fauna",
        "a photo of a bear": "fauna",
        "a photo of a wolf": "fauna",
        "a photo of a fox": "fauna",
        "a photo of a wild boar": "fauna",
        "a photo of a bird": "fauna",
        "a photo of a hare": "fauna",
        "a photo of a person": "threat",
        "a photo of a car or truck": "threat",
        "a photo of an empty forest": "empty",
    },
    # спутниковые/аэроснимки: состояние земель
    "satellite": {
        "satellite image of dense green forest": "other",
        "satellite image of a clear-cut deforested area": "threat",
        "satellite image of a burn scar after wildfire": "threat",
        "satellite image of a wildfire with smoke": "threat",
        "satellite image of a lake or river": "other",
        "satellite image of farmland": "other",
    },
}


def categorize_audio_label(label: str) -> str:
    """Относит метку AudioSet к fauna / threat / other."""
    low = label.lower()
    if any(k in low for k in THREAT_KEYWORDS):
        return "threat"
    if any(k in low for k in FAUNA_KEYWORDS):
        return "fauna"
    return "other"
