import json
from app.database import get_connection


# Retrieve active curriculum
def get_active_curriculum(learner_id: int):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT *
            FROM curricula
            WHERE learner_id = %s
            AND status = 'active'
            """,
            (learner_id,),
        )

        return cursor.fetchone()

    finally:
        cursor.close()
        connection.close()


# Retrieve curriculum history
def get_curriculum_history(learner_id: int):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT *
            FROM curricula
            WHERE learner_id = %s
            ORDER BY version DESC
            """,
            (learner_id,),
        )

        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


# Establish next curriculum version
def get_next_curriculum_version(learner_id: int):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT COALESCE(MAX(version), 0) + 1 AS next_version
            FROM curricula
            WHERE learner_id = %s
            """,
            (learner_id,),
        )

        return cursor.fetchone()["next_version"]

    finally:
        cursor.close()
        connection.close()


# Establish next learning level
def get_next_level_number(learner_id: int):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT COALESCE(MAX(cl.level_number), 0) + 1 AS next_level
            FROM curriculum_levels cl
            JOIN curricula c ON c.id = cl.curriculum_id
            WHERE c.learner_id = %s
            AND cl.status = 'completed'
            """,
            (learner_id,),
        )

        return cursor.fetchone()["next_level"]

    finally:
        cursor.close()
        connection.close()


# Retrieve curriculum with levels, topics and projects
def get_curriculum_details(curriculum_id: int):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        # Retrieve curriculum
        cursor.execute(
            "SELECT * FROM curricula WHERE id = %s",
            (curriculum_id,),
        )

        curriculum = cursor.fetchone()

        if curriculum is None:
            return None

        # Retrieve levels
        cursor.execute(
            """
            SELECT *
            FROM curriculum_levels
            WHERE curriculum_id = %s
            ORDER BY
                CASE status
                    WHEN 'in_progress' THEN 1
                    WHEN 'available' THEN 2
                    WHEN 'locked' THEN 3
                    WHEN 'completed' THEN 4
                END,
                level_number
            """,
            (curriculum_id,),
        )

        levels = cursor.fetchall()

        for level in levels:

            # Retrieve learning topics
            cursor.execute(
                """
                SELECT *
                FROM curriculum_topics
                WHERE level_id = %s
                ORDER BY position
                """,
                (level["id"],),
            )

            topics = cursor.fetchall()

            for topic in topics:

                # Retrieve learning resources
                cursor.execute(
                    """
                    SELECT *
                    FROM learning_resources
                    WHERE topic_id = %s
                    ORDER BY position, id
                    """,
                    (topic["id"],),
                )

                resources = cursor.fetchall()

                required = [
                    resource for resource in resources
                    if resource["is_required"]
                ]

                topic["resources"] = resources

                topic["resources_completed"] = bool(required) and all(
                    resource["status"] == "completed"
                    for resource in required
                )

                topic["theory_taught"] = topic["taught_at"] is not None
                topic["understood"] = topic["understood_at"] is not None
                topic["project_applied"] = topic["applied_at"] is not None

            level["topics"] = topics

            # Retrieve practical project
            cursor.execute(
                """
                SELECT *
                FROM curriculum_projects
                WHERE level_id = %s
                """,
                (level["id"],),
            )

            level["project"] = cursor.fetchone()
            level["progress"] = calculate_level_progress(level)
            level["permissions"] = get_level_permissions(level) 

        curriculum["levels"] = levels

        return curriculum

    finally:
        cursor.close()
        connection.close()



# Calculate learning level progress
def calculate_level_progress(level: dict):
    topics = level.get("topics", [])
    project = level.get("project")

    total_requirements = len(topics) * 4 + 1
    completed_requirements = 0

    for topic in topics:
        completed_requirements += sum([
            bool(topic["resources_completed"]),
            bool(topic["theory_taught"]),
            bool(topic["understood"]),
            bool(topic["project_applied"]),
        ])

    project_completed = (
        project is not None
        and project["status"] == "completed"
    )

    if project_completed:
        completed_requirements += 1

    progress = (
        completed_requirements * 100
        // total_requirements
    )

    return {
        "progress_percentage": progress,
        "completed_requirements": completed_requirements,
        "total_requirements": total_requirements,
        "project_completed": project_completed,
        "eligible_for_completion": (
            bool(topics)
            and completed_requirements == total_requirements
        ),
    }


# Establish permitted learning activities
def get_level_permissions(level: dict):
    progress = calculate_level_progress(level)
    project = level.get("project")

    project_status = (
        project["status"] if project else None
    )

    active_level = level["status"] in (
        "available",
        "in_progress",
    )

    return {
        "can_teach": active_level,

        "can_setup_project": (
            active_level
            and project_status in (
                "not_started",
                "setup_failed",
            )
        ),

        "can_start_build": (
            active_level
            and project_status == "ready"
        ),

        "can_continue_build": (
            project_status == "in_progress"
        ),

        "can_replace_project": (
            active_level
            and project_status == "not_started"
        ),

        "can_complete_level": (
            active_level
            and progress["eligible_for_completion"]
        ),

        "teaching_only": (
            active_level
            and progress["project_completed"]
            and not progress["eligible_for_completion"]
        ),
    }

# Save a complete generated curriculum
def save_curriculum(learner_id: int, curriculum: dict, job_id: int):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        connection.start_transaction()

        # Lock learner during curriculum creation
        cursor.execute(
            """
            SELECT id FROM learning_profiles
            WHERE id = %s
            FOR UPDATE
            """,
            (learner_id,),
        )

        if cursor.fetchone() is None:
            raise ValueError("Learner not found.")

        # Prevent replacing unfinished curricula
        cursor.execute(
            """
            SELECT id FROM curricula
            WHERE learner_id = %s
            AND status = 'active'
            """,
            (learner_id,),
        )

        if cursor.fetchone():
            raise ValueError("Learner already has an active curriculum.")

        # Determine curriculum version
        cursor.execute(
            """
            SELECT COALESCE(MAX(version), 0) + 1 AS next_version
            FROM curricula
            WHERE learner_id = %s
            """,
            (learner_id,),
        )

        version = cursor.fetchone()["next_version"]

        # Determine starting level number
        cursor.execute(
            """
            SELECT COALESCE(MAX(cl.level_number), 0) + 1 AS next_level
            FROM curriculum_levels cl
            JOIN curricula c ON c.id = cl.curriculum_id
            WHERE c.learner_id = %s
            AND cl.status = 'completed'
            """,
            (learner_id,),
        )

        next_level = cursor.fetchone()["next_level"]

        # Create curriculum
        cursor.execute(
            """
            INSERT INTO curricula (
                learner_id, version, title, overview, status
            )
            VALUES (%s, %s, %s, %s, 'active')
            """,
            (
                learner_id,
                version,
                curriculum["title"],
                curriculum["overview"],
            ),
        )

        curriculum_id = cursor.lastrowid

        # Create curriculum levels
        for index, level in enumerate(curriculum["levels"]):

            cursor.execute(
                """
                INSERT INTO curriculum_levels (
                    curriculum_id,
                    level_number,
                    title,
                    description,
                    learning_objectives,
                    status
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    curriculum_id,
                    next_level + index,
                    level["title"],
                    level["description"],
                    level["learning_objectives"],
                    "available" if index == 0 else "locked",
                ),
            )

            level_id = cursor.lastrowid

            # Create learning topics
            for position, topic in enumerate(
                level["topics"], start=1
            ):
                cursor.execute(
                    """
                    INSERT INTO curriculum_topics (
                        level_id,
                        position,
                        title,
                        description,
                        category,
                        learning_objectives,
                        assessment_criteria,
                        practical_application
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        level_id,
                        position,
                        topic["title"],
                        topic["description"],
                        topic["category"],
                        topic["learning_objectives"],
                        topic["assessment_criteria"],
                        topic["practical_application"],
                    ),
                )

            # Create practical project
            project = level["project"]

            cursor.execute(
                """
                INSERT INTO curriculum_projects (
                    level_id,
                    title,
                    description,
                    purpose,
                    technical_requirements,
                    acceptance_criteria,
                    technology_stack
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    level_id,
                    project["title"],
                    project["description"],
                    project["purpose"],
                    project["technical_requirements"],
                    project["acceptance_criteria"],
                    json.dumps(project["technology_stack"]),
                ),
            )

        # Complete generation within the same transaction
        cursor.execute(
            """
            UPDATE curriculum_generation_jobs
            SET
                curriculum_id = %s,
                status = 'completed',
                current_stage = 'completed',
                progress_percentage = 100,
                progress_message = 'Your curriculum is ready.',
                estimated_seconds_remaining = 0,
                completed_at = CURRENT_TIMESTAMP
            WHERE id = %s
            AND learner_id = %s
            AND status = 'running'
            """,
            (curriculum_id, job_id, learner_id),
        )

        if cursor.rowcount != 1:
            raise ValueError("Generation job is not active.")

        connection.commit()

        return curriculum_id

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()