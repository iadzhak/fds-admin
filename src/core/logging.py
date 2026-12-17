import logging
from typing import Literal

LOGGERS = Literal['telegram', 'inbox', 'ai', 'outbox', 'retention']


def get_logger(name: LOGGERS) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(
            logging.Formatter(
                fmt='%(asctime)s | %(levelname)s | %(name)s | %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S',
            )
        )
        logger.addHandler(handler)
    logger.propagate = False
    return logger
