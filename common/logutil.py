import logging

_FORMAT = "%(asctime)s %(levelname)s %(name)s: %(message)s"


def get_logger(name, level=logging.INFO):
    """Shared logger over stdlib logging. basicConfig is idempotent (no-op if root already has a handler)."""
    logging.basicConfig(format=_FORMAT, level=level)
    return logging.getLogger(name)