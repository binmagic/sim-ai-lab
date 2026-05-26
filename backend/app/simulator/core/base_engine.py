from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.simulator.context.simulation_context import SimulationContext


class BaseEngine(ABC):
    """Uniform lifecycle interface for all simulation engines.

    P0 uses sync daily ticks; SimPy discrete-event swap point is TimelineEngine.tick().
    """

    @abstractmethod
    def initialize(self, ctx: SimulationContext) -> None:
        """Called once before the simulation loop starts."""

    @abstractmethod
    def update(self, ctx: SimulationContext) -> None:
        """Called every tick (one game day) to advance engine state."""

    def shutdown(self, ctx: SimulationContext) -> None:
        """Called once after the simulation loop ends. Override if needed."""
