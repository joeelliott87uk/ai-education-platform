from fastapi import (
    APIRouter,
    BackgroundTasks,
    HTTPException,
)

from app.resource_service import (
    request_next_resource,
    get_learning_resource_dashboard,
    begin_learning_resource,
    finish_learning_resource,
    dismiss_learning_resource,
)

from app.resource_job_repository import (
    get_resource_job,
)

from app.learning_assistant import (
    execute_resource_job,
)


# Learning resource router
router = APIRouter(
    prefix="/academy",
    tags=["Learning Resources"],
)


# Schedule pending discovery jobs
def schedule_discovery(
    background_tasks: BackgroundTasks,
    job: dict | None,
):
    if job and job["status"] == "pending":

        background_tasks.add_task(
            execute_resource_job,
            job["id"],
        )


# Retrieve learner's resource dashboard
@router.get("/learners/{learner_id}/resources")
def get_resources(learner_id: int):

    try:
        return get_learning_resource_dashboard(
            learner_id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        ) from error


# Request the next educational resource
@router.post(
    "/learners/{learner_id}/resources/discover",
    status_code=202,
)
def discover_resource(
    learner_id: int,
    background_tasks: BackgroundTasks,
):

    try:

        job = request_next_resource(
            learner_id=learner_id,
            trigger_type="manual_retry",
        )

        schedule_discovery(
            background_tasks,
            job,
        )

        return job

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error


# Retrieve discovery job progress
@router.get("/resource-jobs/{job_id}")
def get_discovery_job(job_id: int):

    job = get_resource_job(job_id)

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Resource discovery job not found.",
        )

    return job


# Start learning resource
@router.post(
    "/learners/{learner_id}/resources/{resource_id}/start"
)
def start_learning(
    learner_id: int,
    resource_id: int,
):

    try:
        return begin_learning_resource(
            learner_id,
            resource_id,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error


# Complete learning resource
@router.post(
    "/learners/{learner_id}/resources/{resource_id}/complete"
)
def complete_learning(
    learner_id: int,
    resource_id: int,
    background_tasks: BackgroundTasks,
):

    try:

        result = finish_learning_resource(
            learner_id,
            resource_id,
        )

        # Automatically discover the next required resource
        schedule_discovery(
            background_tasks,
            result["discovery_job"],
        )

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error


# Dismiss optional learning resource
@router.post(
    "/learners/{learner_id}/resources/{resource_id}/skip"
)
def skip_learning(
    learner_id: int,
    resource_id: int,
):

    try:
        return dismiss_learning_resource(
            learner_id,
            resource_id,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error