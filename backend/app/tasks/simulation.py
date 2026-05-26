from __future__ import annotations

from app.tasks.celery_app import celery_app


@celery_app.task(bind=True, name="tasks.run_simulation")
def run_simulation(self, experiment_id: str, seed: int = 42) -> dict:
    """Run a full simulation for the given experiment.

    Args:
        experiment_id: ID of the experiment to run.
        seed: RNG seed for reproducibility.

    Returns:
        Dict with status and result summary.
    """
    self.update_state(state="PROGRESS", meta={"step": "initializing"})
    # TODO: wire up SimulationService
    return {"experiment_id": experiment_id, "status": "completed"}


@celery_app.task(bind=True, name="tasks.stop_simulation")
def stop_simulation(self, experiment_id: str) -> dict:
    return {"experiment_id": experiment_id, "status": "stopped"}


@celery_app.task(bind=True, name="tasks.replay_simulation")
def replay_simulation(self, experiment_id: str) -> dict:
    return {"experiment_id": experiment_id, "status": "replayed"}
