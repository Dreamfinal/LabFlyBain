"""LAB-002 social-radar acquisition and causal folding helpers."""

from .fold import ApplyResult, EvidenceError, Fold, Tombstone, iter_envelopes

__all__ = [
    "ApplyResult",
    "CollectorConfig",
    "DEFAULT_COLLECTIONS",
    "DEFAULT_ENDPOINT",
    "EvidenceError",
    "Fold",
    "JetstreamCollector",
    "Tombstone",
    "build_subscribe_uri",
    "iter_envelopes",
]


def __getattr__(name: str):
    if name in {"CollectorConfig", "DEFAULT_COLLECTIONS", "DEFAULT_ENDPOINT", "JetstreamCollector", "build_subscribe_uri"}:
        from . import collector
        return getattr(collector, name)
    raise AttributeError(name)
