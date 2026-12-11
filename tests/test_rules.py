from ecomonitor.models import Detection
from ecomonitor.rules import check_richness_drop, check_threats, check_weather, zscore
from ecomonitor.taxonomy import categorize_audio_label


def test_categorize():
    assert categorize_audio_label("Chainsaw") == "threat"
    assert categorize_audio_label("Bird vocalization, bird call, bird song") == "fauna"
    assert categorize_audio_label("Music") == "other"


def test_threat_alert_and_threshold():
    hi = Detection("a.wav", "audio", "Gunshot, gunfire", "threat", 0.6)
    lo = Detection("a.wav", "audio", "Chainsaw", "threat", 0.1)
    assert len(check_threats([hi, lo])) == 1


def test_richness_drop():
    assert check_richness_drop([5, 6, 5, 4], 1, "f")          # падение -> оповещение
    assert not check_richness_drop([5, 6, 5, 4], 4, "f")      # норма
    assert not check_richness_drop([5], 0, "f")               # мало истории


def test_weather_rules():
    w = {"temp": 32, "humidity": 15, "wind": 8, "pm25": 80}
    rules = {a.rule for a in check_weather(w, [])}
    assert {"air_quality", "fire_risk"} <= rules


def test_zscore():
    assert zscore(10, [1, 1, 1]) == 0.0                       # нулевой разброс
    assert zscore(5, [1, 2, 3]) > 3
