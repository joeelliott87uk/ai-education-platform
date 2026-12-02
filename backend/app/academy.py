from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel, Field

from app.image_storage import save_image, delete_image

from app.learning_repository import (
    get_learners,
    get_learner,
    create_learner,
    update_learner,
    delete_learner,
    get_selected_learner,
    set_selected_learner,
)

from fastapi import BackgroundTasks
from mysql.connector.errors import IntegrityError

from app.curriculum_service import generate_curriculum

from app.curriculum_repository import (
    get_active_curriculum,
    get_curriculum_details,
    get_curriculum_history,
)

from app.generation_repository import (
    create_generation_job,
    get_generation_job,
    get_active_generation_job,
)

router = APIRouter(prefix="/academy", tags=["Academy"])


# Learner profile validation
class LearnerProfile(BaseModel):
    display_name: str = Field(min_length=1, max_length=255)
    profile_image_path: str | None = None
    background: str | None = None
    technical_knowledge: str | None = None
    career_objectives: str | None = None
    areas_of_interest: str | None = None
    project_ambitions: str | None = None
    learning_preferences: str | None = None
    learning_challenges: str | None = None


# Learner selection validation
class LearnerSelection(BaseModel):
    learner_id: int | None = None


# List learners
@router.get("/learners")
def list_learners():
    return get_learners()


# Retrieve learner
@router.get("/learners/{learner_id}")
def retrieve_learner(learner_id: int):
    learner = get_learner(learner_id)

    if learner is None:
        raise HTTPException(404, "Learner not found.")

    return learner


# Add learner
@router.post("/learners", status_code=201)
def add_learner(profile: LearnerProfile):
    learner_id = create_learner(profile.model_dump())
    return get_learner(learner_id)


# Edit learner
@router.put("/learners/{learner_id}")
def edit_learner(learner_id: int, profile: LearnerProfile):
    existing = get_learner(learner_id)

    if existing is None:
        raise HTTPException(404, "Learner not found.")

    update_learner(learner_id, profile.model_dump())

    # Remove previous image if replaced or removed
    old_image = existing["profile_image_path"]

    if old_image != profile.profile_image_path:
        delete_image(old_image)

    return get_learner(learner_id)


# Remove learner
@router.delete("/learners/{learner_id}")
def remove_learner(learner_id: int):
    existing = get_learner(learner_id)

    if existing is None:
        raise HTTPException(404, "Learner not found.")

    if not delete_learner(learner_id):
        raise HTTPException(404, "Learner not found.")

    # Remove associated profile image
    delete_image(existing["profile_image_path"])

    return {"deleted": True}


# Upload learner profile image
@router.post("/images", status_code=201)
def upload_learner_image(file: UploadFile = File(...)):
    try:
        content = file.file.read()

        image_path = save_image(
            content=content,
            category="learners",
        )

        return {"image_path": image_path}

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    finally:
        file.file.close()


# Retrieve saved learner selection
@router.get("/selection")
def retrieve_selection():
    return {
        "learner_id": get_selected_learner()
    }


# Update saved learner selection
@router.put("/selection")
def update_selection(selection: LearnerSelection):
    learner_id = selection.learner_id

    if learner_id is not None:
        if get_learner(learner_id) is None:
            raise HTTPException(404, "Learner not found.")

    set_selected_learner(learner_id)

    return {"learner_id": learner_id}

# Start curriculum generation
@router.post(
    "/learners/{learner_id}/curriculum/generate",
    status_code=202,
)
def start_curriculum_generation(
    learner_id: int,
    background_tasks: BackgroundTasks,
):
    if get_learner(learner_id) is None:
        raise HTTPException(404, "Learner not found.")

    if get_active_curriculum(learner_id):
        raise HTTPException(
            409,
            "Complete the active curriculum first.",
        )

    # Return existing job rather than duplicate generation
    existing_job = get_active_generation_job(learner_id)

    if existing_job:
        return existing_job

    history = get_curriculum_history(learner_id)

    generation_type = (
        "regeneration" if history else "initial"
    )

    try:
        job_id = create_generation_job(
            learner_id,
            generation_type,
        )

    except IntegrityError:
        existing_job = get_active_generation_job(learner_id)

        if existing_job:
            return existing_job

        raise

    # Execute generation in the background
    background_tasks.add_task(
        generate_curriculum,
        job_id,
    )

    return get_generation_job(job_id)


# Retrieve generation progress
@router.get("/generation/{job_id}")
def retrieve_generation_progress(job_id: int):
    job = get_generation_job(job_id)

    if job is None:
        raise HTTPException(404, "Generation job not found.")

    return job


# Retrieve active generation for learner
@router.get("/learners/{learner_id}/generation")
def retrieve_active_generation(learner_id: int):
    if get_learner(learner_id) is None:
        raise HTTPException(404, "Learner not found.")

    return get_active_generation_job(learner_id)


# Retrieve current curriculum
@router.get("/learners/{learner_id}/curriculum")
def retrieve_curriculum(learner_id: int):
    if get_learner(learner_id) is None:
        raise HTTPException(404, "Learner not found.")

    curriculum = get_active_curriculum(learner_id)

    if curriculum is None:
        history = get_curriculum_history(learner_id)

        if not history:
            return None

        curriculum = history[0]

    return get_curriculum_details(curriculum["id"])