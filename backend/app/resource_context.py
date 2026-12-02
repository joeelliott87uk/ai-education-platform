from app.learning_context import get_learning_context

from app.curriculum_repository import (
    get_active_curriculum,
    get_curriculum_details,
)

from app.resource_repository import (
    get_outstanding_resources,
)


# Identify the next topic requiring educational resources
def get_next_learning_topic(level: dict):

    for topic in level["topics"]:

        resources = topic.get("resources", [])

        required_videos = [
            resource
            for resource in resources
            if resource["is_required"]
            and resource["resource_type"] == "video"
        ]

        # No required video has been assigned
        if not required_videos:
            return topic

    return None


# Assemble educational context for Luna
def get_resource_context(learner_id: int):

    # Retrieve active curriculum
    active_curriculum = get_active_curriculum(learner_id)

    if active_curriculum is None:
        return None

    curriculum = get_curriculum_details(
        active_curriculum["id"]
    )

    if curriculum is None:
        return None

    # Identify current learning level
    current_level = next(
        (
            level
            for level in curriculum["levels"]
            if level["status"] in (
                "available",
                "in_progress",
            )
        ),
        None,
    )

    if current_level is None:
        return None

    # Retrieve existing outstanding resources
    outstanding_resources = get_outstanding_resources(
        learner_id
    )

    # Identify outstanding required videos
    pending_videos = [
        resource
        for resource in outstanding_resources
        if resource["is_required"]
        and resource["resource_type"] == "video"
    ]

    # Avoid assigning another video prematurely
    if pending_videos:
        return None

    # Identify next topic
    next_topic = get_next_learning_topic(current_level)

    if next_topic is None:
        return None

    # Retrieve educational history
    education = get_learning_context(learner_id)

    # Assemble previously assigned resources
    resource_history = []

    for level in curriculum["levels"]:
        for topic in level["topics"]:
            for resource in topic.get("resources", []):

                resource_history.append({
                    "topic_title": topic["title"],
                    "title": resource["title"],
                    "resource_url": resource["resource_url"],
                    "resource_type": resource["resource_type"],
                    "status": resource["status"],
                })

    # Return structured educational context
    return {
        "learner_id": learner_id,

        "education": education,

        "curriculum": {
            "title": curriculum["title"],
            "overview": curriculum["overview"],
        },

        "current_level": {
            "level_number": current_level["level_number"],
            "title": current_level["title"],
            "description": current_level["description"],
            "learning_objectives": (
                current_level["learning_objectives"]
            ),
        },

        "current_project": current_level.get("project"),

        "target_topic": {
            "id": next_topic["id"],
            "title": next_topic["title"],
            "description": next_topic["description"],
            "category": next_topic["category"],
            "learning_objectives": (
                next_topic["learning_objectives"]
            ),
            "assessment_criteria": (
                next_topic["assessment_criteria"]
            ),
            "practical_application": (
                next_topic["practical_application"]
            ),
        },

        "resource_history": resource_history,
    }