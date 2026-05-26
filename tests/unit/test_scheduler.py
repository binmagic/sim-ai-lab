from __future__ import annotations

from app.simulator.events.base import ResourceEvent
from app.simulator.scheduler.scheduler import Scheduler


def test_schedule_and_pop_same_day():
    s = Scheduler()
    e = ResourceEvent(timestamp=1)
    s.schedule(e, delay_days=0)
    result = list(s.pop_due(1))
    assert result == [e]


def test_delay_not_yet_due():
    s = Scheduler()
    e = ResourceEvent(timestamp=1)
    s.schedule(e, delay_days=5)
    assert list(s.pop_due(3)) == []
    assert list(s.pop_due(6)) == [e]


def test_ordering_within_same_day():
    s = Scheduler()
    e1 = ResourceEvent(timestamp=1, delta=1.0)
    e2 = ResourceEvent(timestamp=1, delta=2.0)
    s.schedule(e1, delay_days=0)
    s.schedule(e2, delay_days=0)
    results = list(s.pop_due(1))
    # FIFO within same due_day
    assert results[0] is e1
    assert results[1] is e2


def test_pop_due_clears_heap():
    s = Scheduler()
    s.schedule(ResourceEvent(timestamp=1), delay_days=0)
    list(s.pop_due(1))
    assert list(s.pop_due(1)) == []
