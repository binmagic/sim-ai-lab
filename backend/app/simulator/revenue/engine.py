from __future__ import annotations

from pydantic import BaseModel, Field
import numpy as np


class RevenueConfig(BaseModel):
    """Revenue engine configuration."""

    pay_rate: float = Field(0.05, ge=0.0, le=1.0, description="付费率")
    avg_spend_per_payer: float = Field(200.0, description="付费用户月均消费（元）")
    ltv_months: int = Field(12, description="LTV 计算周期（月）")


class RevenueResult(BaseModel):
    arpu: float   # Average Revenue Per User
    arppu: float  # Average Revenue Per Paying User
    ltv: float    # Lifetime Value
    pay_rate: float
    monthly_revenue: float


class RevenueEngine:
    """Revenue simulation engine.

    Args:
        config: Revenue parameters from YAML.
        rng: Seeded RNG injected from experiment runner.
    """

    def __init__(self, config: RevenueConfig, rng: np.random.Generator) -> None:
        self._config = config
        self._rng = rng

    def simulate(self, agent_count: int) -> RevenueResult:
        """Compute revenue metrics for the given population.

        Args:
            agent_count: Total number of active agents.

        Returns:
            RevenueResult with ARPU, ARPPU, LTV, and monthly revenue.
        """
        noise = self._rng.normal(1.0, 0.1)
        payers = int(agent_count * self._config.pay_rate)
        arppu = self._config.avg_spend_per_payer * noise
        monthly_revenue = payers * arppu
        arpu = monthly_revenue / (agent_count + 1e-9)
        ltv = arpu * self._config.ltv_months

        return RevenueResult(
            arpu=round(arpu, 2),
            arppu=round(arppu, 2),
            ltv=round(ltv, 2),
            pay_rate=self._config.pay_rate,
            monthly_revenue=round(monthly_revenue, 2),
        )
