from mysql.connector.errors import IntegrityError

from app.learning_repository import get_learner

from app.resource_context import get_resource_context

from app.resource_repository import (
    get_resource,
    get_outstanding_resources,
    start_resource,
    complete_resource,
    skip_resource,
)

from app.resource_job_repository import (
    create_resource_job,
    get_resource_job,
    get_active_resource_job,
    get_latest_resource_job,
)


# Request the next educational resource
def request_next_resource(
    learner_id: int,
    trigger_type: str = "manual_retry",
):

    # Validate learner
    if get_learner(learner_id) is None:
        raise ValueError("Learner not found.")

    # Reuse an existing active job
    existing_job = get_active_resource_job(
        learner_id
    )

    if existing_job:
        return existing_job

    # Establish whether another resource is needed
    context = get_resource_context(learner_id)

    if context is None:
        return None

    topic_id = context["target_topic"]["id"]

    try:

        # Create persistent discovery job
        job_id = create_resource_job(
            learner_id=learner_id,
            trigger_type=trigger_type,
            topic_id=topic_id,
        )

    except IntegrityError:

        # Handle concurrent discovery requests
        existing_job = get_active_resource_job(
            learner_id
        )

        if existing_job:
            return existing_job

        raise

    return get_resource_job(job_id)


# Retrieve the learner's current resource dashboard
def get_learning_resource_dashboard(
    learner_id: int,
):

    if get_learner(learner_id) is None:
        raise ValueError("Learner not found.")

    resources = get_outstanding_resources(
        learner_id
    )

    required_resources = [
        resource
        for resource in resources
        if resource["is_required"]
    ]

    optional_resources = [
        resource
        for resource in resources
        if not resource["is_required"]
    ]

    return {
        "learner_id": learner_id,
        "current_resource": (
            required_resources[0]
            if required_resources
            else None
        ),
        "optional_resources": optional_resources,
        "discovery_job": get_latest_resource_job(
            learner_id
        ),
    }


# Validate that a resource belongs to the learner
# and is currently available
def validate_learning_resource(
    learner_id: int,
    resource_id: int,
):

    resources = get_outstanding_resources(
        learner_id
    )

    resource = next(
        (
            item
            for item in resources
            if item["id"] == resource_id
        ),
        None,
    )

    if resource is None:
        raise ValueError(
            "Resource is not available for this learner."
        )

    return resource


# Start an educational resource
def begin_learning_resource(
    learner_id: int,
    resource_id: int,
):

    validate_learning_resource(
        learner_id,
        resource_id,
    )

    start_resource(resource_id)

    return get_resource(resource_id)


# Complete an educational resource
def finish_learning_resource(
    learner_id: int,
    resource_id: int,
):

    resource = validate_learning_resource(
        learner_id,
        resource_id,
    )

    changed = complete_resource(resource_id)

    discovery_job = None

    # Completing required learning triggers discovery
    if changed and resource["is_required"]:

        discovery_job = request_next_resource(
            learner_id=learner_id,
            trigger_type="resource_completed",
        )

    return {
        "resource": get_resource(resource_id),
        "discovery_job": discovery_job,
    }


# Skip optional educational material
def dismiss_learning_resource(
    learner_id: int,
    resource_id: int,
):

    resource = validate_learning_resource(
        learner_id,
        resource_id,
    )

    if resource["is_required"]:
        raise ValueError(
            "Required learning resources cannot be skipped."
        )

    skip_resource(resource_id)

    return get_resource(resource_id)