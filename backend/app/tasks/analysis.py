from __future__ import annotations

from app.tasks.celery_app import celery_app


@celery_app.task(bind=True, name="tasks.analyze_result")
def analyze_result(self, experiment_id: str) -> dict:
    """Run all analyzers (economy, lifecycle, retention, revenue) on results.

    Args:
        experiment_id: ID of the completed experiment.

    Returns:
        Dict with analysis summary per analyzer.
    """
    self.update_state(state="PROGRESS", meta={"step": "economy"})
    # TODO: wire up AnalysisService
    return {"experiment_id": experiment_id, "status": "analyzed"}
