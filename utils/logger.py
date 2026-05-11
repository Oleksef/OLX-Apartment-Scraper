import logging
from pathlib import Path
from sys import stdout


LOG_DIR = Path(__file__).parent.parent / 'logs'
LOG_DIR.mkdir(exist_ok=True)

def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)

    if logger.handlers:
        return logger

    logger.setLevel(logging.DEBUG)

    message_format = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S",
    )

    # Console handler — INFO +
    console = logging.StreamHandler(stdout)
    console.setLevel(logging.INFO)
    console.setFormatter(message_format)

    # File handler — DEBUG+
    file_handler = logging.FileHandler(LOG_DIR / "scraper.log", encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(message_format)

    logger.addHandler(console)
    logger.addHandler(file_handler)

    return logger
