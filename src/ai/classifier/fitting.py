from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from src.core import get_logger

logger = get_logger('ai')


def train_model(text_labels: list[tuple[str, str]], model_path: str | Path) -> None:
    texts, labels = zip(*text_labels, strict=True)
    model = Pipeline(
        [
            (
                'tfidf',
                TfidfVectorizer(
                    lowercase=True,
                    stop_words=None,
                    ngram_range=(1, 2),
                    min_df=1,
                    max_features=5000,
                ),
            ),
            (
                'clf',
                LogisticRegression(
                    max_iter=1000, solver='lbfgs', class_weight='balanced'
                ),
            ),
        ]
    )
    model.fit(texts, labels)
    joblib.dump(model, model_path)
    logger.info('Тренировка классификатора завершена, модель сохранена.')
