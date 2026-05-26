from __future__ import annotations

from pydantic import BaseModel, Field


class WorldState(BaseModel):
    server_day: int = 1
    season: str = "S1"
    weather: str = "normal"
    event_status: dict[str, bool] = Field(default_factory=dict)


class PlayerState(BaseModel):
    player_id: str
    level: int = 1
    power: float = 50.0
    gold: float = 0.0
    diamond: float = 0.0
    vip: int = 0
    fatigue: float = 0.0
    total_exp: float = 0.0
    # lifecycle state
    satisfaction: float = 0.8
    retention_intent: float = 0.9
    stage: str = "newcomer"
    content_completion_rate: float = 0.0
    graduation_days: float = 120.0
    active: bool = True


class BuildingState(BaseModel):
    building_id: str
    level: int = 1
    production: float = 0.0
    efficiency: float = 1.0


class EconomyState(BaseModel):
    total_gold_income: float = 0.0
    total_gold_cost: float = 0.0
    last_inflation_rate: float = 0.0
    last_net_output: float = 0.0
    last_gold_income: float = 0.0
    last_gold_cost: float = 0.0

    def apply_economy_result(
        self,
        gold_income: float,
        gold_cost: float,
        inflation_rate: float,
        net_output: float,
    ) -> None:
        self.total_gold_income += gold_income
        self.total_gold_cost += gold_cost
        self.last_inflation_rate = inflation_rate
        self.last_net_output = net_output
        self.last_gold_income = gold_income
        self.last_gold_cost = gold_cost


class Population(BaseModel):
    size: int = 100
    archetype: str = "f2p"
    daily_exp_base: float = 150.0
    exp_variance: float = 0.1
    churn_base_rate: float = 0.005
    satisfaction_decay: float = 0.002
