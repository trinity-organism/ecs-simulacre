"""Dependency injection: singleton SimulacreEngine for the API."""

from __future__ import annotations

import threading
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ecs_simulacre.app import SimulacreEngine

_engine: SimulacreEngine | None = None
_lock = threading.Lock()


def get_engine() -> "SimulacreEngine":
    """Return the singleton engine. Raises RuntimeError if not initialised."""
    if _engine is None:
        raise RuntimeError("SimulacreEngine not initialised — call init_engine() first")
    return _engine


def init_engine(engine: "SimulacreEngine") -> None:
    """Set the singleton engine (called once at lifespan startup)."""
    global _engine
    with _lock:
        _engine = engine


def close_engine() -> None:
    """Close and clear the singleton engine."""
    global _engine
    with _lock:
        if _engine is not None:
            _engine.close()
            _engine = None
