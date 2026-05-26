from __future__ import annotations

from app.tasks.celery_app import celery_app


@celery_app.task(bind=True, name="tasks.generate_report")
def generate_report(
    self, experiment_id: str, formats: list[str] | None = None
) -> dict:
    """Generate analysis reports in the requested formats.

    Args:
        experiment_id: ID of the analyzed experiment.
        formats: Output formats — "markdown", "html", "pdf". Defaults to ["markdown"].

    Returns:
        Dict with report paths per format.
    """
    formats = formats or ["markdown"]
    self.update_state(state="PROGRESS", meta={"step": "generating", "formats": formats})
    # TODO: wire up ReportService
    return {"experiment_id": experiment_id, "formats": formats, "status": "generated"}
