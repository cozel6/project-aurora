import logging

_FORMAT = "%(asctime)s %(levelname)s %(name)s: %(message)s"


def get_logger(name, level=logging.INFO):
    """Logger comun peste stdlib logging. basicConfig e idempotent (no-op dacă
    root are deja handler)"""
    logging.basicConfig(format=_FORMAT, level=level)
    return logging.getLogger(name)