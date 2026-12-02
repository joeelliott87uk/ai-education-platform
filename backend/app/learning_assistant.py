import logging

from app.learning_assistant_config import (
    LEARNING_ASSISTANT_MAX_SEARCH_ATTEMPTS,
)

from app.resource_context import get_resource_context
from app.resource_queries import generate_resource_query
from app.resource_search import search_resources
from app.resource_verification import verify_video_candidates
from app.resource_selection import select_learning_resource

from app.resource_job_repository import (
    get_resource_job,
    claim_resource_job,
    update_resource_job,
    complete_resource_assignment,
    complete_unrequired_resource_job,
    fail_resource_job,
)


logger = logging.getLogger(__name__)


# Execute a persistent resource discovery job
def execute_resource_job(job_id: int):

    # Prevent duplicate paid execution
    if not claim_resource_job(job_id):
        return

    previous_attempts = []
    verified_candidates = {}
    research_summaries = []

    try:

        # Retrieve discovery job
        job = get_resource_job(job_id)

        if job is None:
            raise ValueError(
                "Resource discovery job not found."
            )

        learner_id = job["learner_id"]

        # Establish educational requirements
        context = get_resource_context(learner_id)

        if context is None:

            complete_unrequired_resource_job(
                job_id,
                "No new learning resource is required.",
            )

            return

        topic = context["target_topic"]
        topic_id = topic["id"]

        if (
            job["topic_id"] is not None
            and job["topic_id"] != topic_id
        ):
            raise ValueError(
                "Discovery topic is no longer eligible."
            )

        selection = None

        # Search and recommendation loop
        for attempt in range(
            1,
            LEARNING_ASSISTANT_MAX_SEARCH_ATTEMPTS + 1,
        ):

            attempt_record = {
                "attempt": attempt,
                "query": None,
                "outcome": None,
            }

            try:

                # Generate search query
                update_resource_job(
                    job_id=job_id,
                    stage="planning_search",
                    message=(
                        "Luna is reviewing your learning objectives..."
                    ),
                    search_attempts=attempt,
                    search_history=previous_attempts,
                    topic_id=topic_id,
                )

                search_plan = generate_resource_query(
                    context=context,
                    previous_attempts=previous_attempts,
                )

                query = search_plan["query"]

                attempt_record["query"] = query

                attempt_record["target_concept"] = (
                    search_plan["target_concept"]
                )

                logger.info(
                    "Resource job %s, search %s: %s",
                    job_id,
                    attempt,
                    query,
                )

                # Discover educational resources
                update_resource_job(
                    job_id=job_id,
                    stage="searching",
                    message=(
                        "Searching for relevant educational videos..."
                    ),
                    search_attempts=attempt,
                    search_history=[
                        *previous_attempts,
                        attempt_record,
                    ],
                    topic_id=topic_id,
                )

                search_result = search_resources(query)

                research_summaries.append(
                    search_result["research_summary"]
                )

                # Verify discovered candidates
                update_resource_job(
                    job_id=job_id,
                    stage="verifying",
                    message=(
                        "Checking educational resource availability..."
                    ),
                    search_attempts=attempt,
                    search_history=[
                        *previous_attempts,
                        attempt_record,
                    ],
                    topic_id=topic_id,
                )

                candidates = verify_video_candidates(
                    search_result["sources"]
                )

                for candidate in candidates:

                    verified_candidates[
                        candidate["resource_url"]
                    ] = candidate

                attempt_record["verified_candidates"] = len(
                    candidates
                )

                # Reformulate unsuccessful searches
                if not verified_candidates:

                    attempt_record["outcome"] = (
                        "No verified candidates found."
                    )

                    previous_attempts.append(
                        attempt_record
                    )

                    continue

                # Select educationally appropriate resource
                update_resource_job(
                    job_id=job_id,
                    stage="selecting",
                    message=(
                        "Selecting the most relevant learning resource..."
                    ),
                    search_attempts=attempt,
                    search_history=[
                        *previous_attempts,
                        attempt_record,
                    ],
                    topic_id=topic_id,
                )

                selection = select_learning_resource(
                    context=context,
                    candidates=list(
                        verified_candidates.values()
                    ),
                    research_summary="\n\n".join(
                        research_summaries
                    ),
                )

                attempt_record["outcome"] = (
                    "Resource successfully selected."
                )

                previous_attempts.append(
                    attempt_record
                )

                break

            except Exception as error:

                logger.exception(
                    "Resource job %s, attempt %s failed.",
                    job_id,
                    attempt,
                )

                attempt_record["outcome"] = (
                    type(error).__name__
                )

                previous_attempts.append(
                    attempt_record
                )

        # Persist final discovery history
        update_resource_job(
            job_id=job_id,
            stage="reviewing",
            message="Reviewing discovery results...",
            search_attempts=len(previous_attempts),
            search_history=previous_attempts,
            topic_id=topic_id,
        )

        # Handle unsuccessful discovery
        if selection is None:

            fail_resource_job(
                job_id,
                "Discovery attempts exhausted. Retry required.",
            )

            return

        # Recheck current educational requirements
        latest_context = get_resource_context(
            learner_id
        )

        if (
            latest_context is None
            or latest_context["target_topic"]["id"]
            != topic_id
        ):

            complete_unrequired_resource_job(
                job_id,
                "Learning requirements changed during discovery.",
            )

            return

        # Prepare atomic assignment
        update_resource_job(
            job_id=job_id,
            stage="saving",
            message="Saving your next learning resource...",
            search_attempts=len(previous_attempts),
            search_history=previous_attempts,
            topic_id=topic_id,
        )

        # Save resources and complete job together
        result = complete_resource_assignment(
            job_id=job_id,
            selection=selection,
        )

        logger.info(
            "Resource job %s completed. Resource ID: %s",
            job_id,
            result["resource_id"],
        )

        return result

    except Exception:

        logger.exception(
            "Resource discovery job %s failed.",
            job_id,
        )

        fail_resource_job(
            job_id,
            "Resource discovery failed. Check backend logs.",
        )

        return None