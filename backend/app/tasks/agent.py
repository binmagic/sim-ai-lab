from __future__ import annotations

from app.tasks.celery_app import celery_app


@celery_app.task(bind=True, name="tasks.agent_reflection")
def agent_reflection(self, agent_id: str, day: int, day_log: dict) -> dict:
    """Trigger end-of-day LLM reflection for a single agent.

    Args:
        agent_id: Target agent ID.
        day: Simulation day number.
        day_log: Summary of the day's events for this agent.

    Returns:
        Dict with reflection result.
    """
    # TODO: load agent from state store, call reflect(), persist memory
    return {"agent_id": agent_id, "day": day, "status": "reflected"}
