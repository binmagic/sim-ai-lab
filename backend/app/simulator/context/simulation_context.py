from __future__ import annotations

import numpy as np

from app.simulator.context.state import EconomyState, PlayerState, Population, WorldState
from app.simulator.events.event_bus import EventBus


class SimulationContext:
    """Central shared state passed to every engine on each tick.

    All engines read from and write to this context; no engine holds
    cross-tick state of its own (except through ctx mutation).
    """

    def __init__(
        self,
        population: Population,
        rng: np.random.Generator,
    ) -> None:
        self.current_day: int = 0
        self.world_state = WorldState()
        self.economy_state = EconomyState()
        self.event_bus = EventBus()
        self.rng = rng
        self.population = population

        self.players: list[PlayerState] = [
            PlayerState(player_id=f"p{i:05d}") for i in range(population.size)
        ]

    @property
    def active_players(self) -> list[PlayerState]:
        return [p for p in self.players if p.active]
