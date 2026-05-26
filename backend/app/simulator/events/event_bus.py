from __future__ import annotations

from collections import defaultdict
from typing import Callable, Type

from .base import Event


class EventBus:
    """Synchronous in-memory pub/sub.

    Each publish() fan-out is synchronous and ordered by subscription time.
    Swap point for async/SimPy upgrade: replace publish() internals only.
    """

    def __init__(self) -> None:
        self._handlers: dict[type[Event], list[Callable[[Event], None]]] = defaultdict(list)

    def subscribe(self, event_type: Type[Event], handler: Callable[[Event], None]) -> None:
        """Register handler for a specific event type."""
        self._handlers[event_type].append(handler)

    def publish(self, event: Event) -> None:
        """Synchronously call all subscribers registered for event's type."""
        for handler in self._handlers[type(event)]:
            handler(event)
