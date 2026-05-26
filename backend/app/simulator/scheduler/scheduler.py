from __future__ import annotations

import heapq
from typing import Iterator

from app.simulator.events.base import Event


class Scheduler:
    """Min-heap event scheduler keyed on (due_day, seq).

    schedule(event, delay_days=0) enqueues; pop_due(day) yields all events
    whose due_day <= day in insertion order within the same day.
    """

    def __init__(self) -> None:
        self._heap: list[tuple[int, int, Event]] = []
        self._seq = 0

    def schedule(self, event: Event, delay_days: int = 0) -> None:
        due = event.timestamp + delay_days
        heapq.heappush(self._heap, (due, self._seq, event))
        self._seq += 1

    def pop_due(self, day: int) -> Iterator[Event]:
        while self._heap and self._heap[0][0] <= day:
            _, _, event = heapq.heappop(self._heap)
            yield event
