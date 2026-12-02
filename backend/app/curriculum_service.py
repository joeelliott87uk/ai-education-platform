import json
import logging

from app.model_provider import OpenAIProvider
from app.learning_context import get_learning_context
from app.curriculum_schema import GeneratedCurriculum

from app.professor_instructions import (
    PROFESSOR_INSTRUCTIONS,
    CURRICULUM_GENERATION_INSTRUCTIONS,
)

from app.curriculum_repository import (
    get_active_curriculum,
    save_curriculum,
)

from app.generation_repository import (
    get_generation_job,
    claim_generation_job,
    update_generation_progress,
    fail_generation_job,
)

from app.resource_service import request_next_resource
from app.learning_assistant import execute_resource_job

logger = logging.getLogger(__name__)


# Execute curriculum generation job
def generate_curriculum(job_id: int):

    # Prevent duplicate model execution
    if not claim_generation_job(job_id):
        return

    try:
        job = get_generation_job(job_id)

        if job is None:
            raise ValueError("Generation job not found.")

        learner_id = job["learner_id"]

        # Check generation eligibility
        if get_active_curriculum(learner_id):
            raise ValueError(
                "Complete the active curriculum first."
            )

        # Assemble educational context
        update_generation_progress(
            job_id,
            "learner_context",
            15,
            "Reviewing your educational profile and history...",
        )

        context = get_learning_context(learner_id)

        # Prepare professor instructions
        instructions = (
            PROFESSOR_INSTRUCTIONS
            + "\n\n"
            + CURRICULUM_GENERATION_INSTRUCTIONS
        )

        messages = [
            {
                "role": "user",
                "content": (
                    "Design the next curriculum for this learner "
                    "using their educational context.\n\n"
                    + json.dumps(
                        context,
                        ensure_ascii=False,
                        default=str,
                    )
                ),
            }
        ]

        # Generate curriculum
        update_generation_progress(
            job_id,
            "curriculum_design",
            30,
            "Astra is designing your learning levels and projects...",
        )

        provider = OpenAIProvider()

        curriculum = provider.generate_structured(
            messages=messages,
            instructions=instructions,
            output_schema=GeneratedCurriculum,
        )

        # Validate generated curriculum
        update_generation_progress(
            job_id,
            "validation",
            80,
            "Checking curriculum structure and requirements...",
        )

        validated_curriculum = GeneratedCurriculum.model_validate(
            curriculum.model_dump()
        )

        # Persist curriculum and complete generation atomically
        update_generation_progress(
            job_id,
            "saving",
            95,
            "Saving your personalised curriculum...",
        )

        curriculum_id = save_curriculum(
            learner_id,
            validated_curriculum.model_dump(),
            job_id,
        )

        # Begin educational resource discovery
        try:
            resource_job = request_next_resource(
                learner_id=learner_id,
                trigger_type="curriculum_generated",
            )

            if (
                resource_job
                and resource_job["status"] == "pending"
            ):
                execute_resource_job(
                    resource_job["id"]
                )

        except Exception:
            logger.exception(
                "Initial resource discovery failed "
                "for learner %s.",
                learner_id,
            )

        return curriculum_id

    except Exception as error:
        logger.exception(
            "Curriculum generation failed for job %s",
            job_id,
        )

        fail_generation_job(
            job_id,
            str(error),
        )

        return None