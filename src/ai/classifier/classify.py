import joblib

from src.core import settings


def classify_message(text: str) -> tuple[str, float]:
    """
    Возвращает (category, confidence).
    category: 'booking' или 'other'
    confidence: вероятность класса (для handoff‑режима)
    """
    clf = joblib.load(settings.ml_classifier_path)
    pred = clf.predict([text])[0]
    proba = clf.predict_proba([text]).max()
    return str(pred), float(proba)
