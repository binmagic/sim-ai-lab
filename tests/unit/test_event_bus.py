from __future__ import annotations

import pytest
from app.simulator.events.base import ResourceEvent, BuildingEvent
from app.simulator.events.event_bus import EventBus


def test_single_subscriber():
    bus = EventBus()
    received = []
    bus.subscribe(ResourceEvent, received.append)
    e = ResourceEvent(timestamp=1, resource="gold", delta=100.0)
    bus.publish(e)
    assert received == [e]


def test_multi_subscriber_fanout():
    bus = EventBus()
    a: list = []
    b: list = []
    bus.subscribe(ResourceEvent, a.append)
    bus.subscribe(ResourceEvent, b.append)
    e = ResourceEvent(timestamp=1)
    bus.publish(e)
    assert len(a) == 1 and len(b) == 1


def test_wrong_type_not_received():
    bus = EventBus()
    received: list = []
    bus.subscribe(ResourceEvent, received.append)
    bus.publish(BuildingEvent(timestamp=1))
    assert received == []


def test_no_leak_between_buses():
    b1, b2 = EventBus(), EventBus()
    got: list = []
    b1.subscribe(ResourceEvent, got.append)
    b2.publish(ResourceEvent(timestamp=1))
    assert got == []
