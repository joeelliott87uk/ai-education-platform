import json

from app.database import get_connection


# Create a resource discovery job
def create_resource_job(
    learner_id: int,
    trigger_type: str,
    topic_id: int | None = None,
):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO learning_resource_jobs (
                learner_id,
                topic_id,
                trigger_type,
                status,
                current_stage,
                progress_message
            )
            VALUES (
                %s, %s, %s,
                'pending',
                'queued',
                'Waiting for Luna...'
            )
            """,
            (
                learner_id,
                topic_id,
                trigger_type,
            ),
        )

        job_id = cursor.lastrowid

        connection.commit()

        return job_id

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


# Retrieve an individual discovery job
def get_resource_job(job_id: int):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT *
            FROM learning_resource_jobs
            WHERE id = %s
            """,
            (job_id,),
        )

        return cursor.fetchone()

    finally:
        cursor.close()
        connection.close()


# Retrieve the learner's active discovery job
def get_active_resource_job(learner_id: int):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT *
            FROM learning_resource_jobs
            WHERE learner_id = %s
                AND status IN ('pending', 'running')
            ORDER BY id DESC
            LIMIT 1
            """,
            (learner_id,),
        )

        return cursor.fetchone()

    finally:
        cursor.close()
        connection.close()


# Retrieve the most recent discovery job
def get_latest_resource_job(learner_id: int):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT *
            FROM learning_resource_jobs
            WHERE learner_id = %s
            ORDER BY id DESC
            LIMIT 1
            """,
            (learner_id,),
        )

        return cursor.fetchone()

    finally:
        cursor.close()
        connection.close()


# Atomically claim a pending discovery job
def claim_resource_job(job_id: int):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            UPDATE learning_resource_jobs

            SET status = 'running',
                current_stage = 'educational_context',
                progress_message =
                    'Reviewing your learning requirements...',
                started_at = CURRENT_TIMESTAMP

            WHERE id = %s
                AND status = 'pending'
            """,
            (job_id,),
        )

        claimed = cursor.rowcount == 1

        connection.commit()

        return claimed

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


# Update discovery progress
def update_resource_job(
    job_id: int,
    stage: str,
    message: str,
    search_attempts: int,
    search_history: list[dict],
    topic_id: int | None = None,
):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            UPDATE learning_resource_jobs

            SET current_stage = %s,
                progress_message = %s,
                search_attempts = %s,
                search_history = %s,
                topic_id = COALESCE(%s, topic_id)

            WHERE id = %s
                AND status = 'running'
            """,
            (
                stage,
                message,
                search_attempts,
                json.dumps(
                    search_history,
                    ensure_ascii=False,
                    default=str,
                ),
                topic_id,
                job_id,
            ),
        )

        changed = cursor.rowcount == 1

        connection.commit()

        return changed

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


# Complete a job when no assignment is necessary
def complete_unrequired_resource_job(
    job_id: int,
    message: str,
):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            UPDATE learning_resource_jobs

            SET status = 'completed',
                current_stage = 'not_required',
                progress_message = %s,
                completed_at = CURRENT_TIMESTAMP

            WHERE id = %s
                AND status = 'running'
            """,
            (
                message,
                job_id,
            ),
        )

        changed = cursor.rowcount == 1

        connection.commit()

        return changed

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


# Record an unsuccessful discovery job
def fail_resource_job(
    job_id: int,
    error_message: str,
):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            UPDATE learning_resource_jobs

            SET status = 'failed',
                current_stage = 'failed',
                progress_message =
                    'Resource discovery requires another attempt.',
                error_message = %s,
                completed_at = CURRENT_TIMESTAMP

            WHERE id = %s
                AND status = 'running'
            """,
            (
                error_message,
                job_id,
            ),
        )

        changed = cursor.rowcount == 1

        connection.commit()

        return changed

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


# Recover interrupted discovery jobs after backend restart
def recover_interrupted_resource_jobs():
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            UPDATE learning_resource_jobs

            SET status = 'interrupted',
                current_stage = 'interrupted',
                progress_message =
                    'Resource discovery was interrupted.',
                error_message =
                    'Backend restarted before discovery completed.',
                completed_at = CURRENT_TIMESTAMP

            WHERE status IN ('pending', 'running')
            """
        )

        recovered = cursor.rowcount

        connection.commit()

        return recovered

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()

# Save selected resources and complete discovery atomically
def complete_resource_assignment(
    job_id: int,
    selection: dict,
):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        connection.start_transaction()

        # Lock the discovery job
        cursor.execute(
            """
            SELECT *
            FROM learning_resource_jobs
            WHERE id = %s
                AND status = 'running'
            FOR UPDATE
            """,
            (job_id,),
        )

        job = cursor.fetchone()

        if job is None:
            raise ValueError(
                "No active resource discovery job found."
            )

        topic_id = selection["topic_id"]

        # Validate topic ownership and curriculum eligibility
        cursor.execute(
            """
            SELECT ct.id

            FROM curriculum_topics ct

            JOIN curriculum_levels cl
                ON ct.level_id = cl.id

            JOIN curricula c
                ON cl.curriculum_id = c.id

            WHERE ct.id = %s
                AND c.learner_id = %s
                AND c.status = 'active'
                AND cl.status IN (
                    'available',
                    'in_progress'
                )

            FOR UPDATE
            """,
            (
                topic_id,
                job["learner_id"],
            ),
        )

        if cursor.fetchone() is None:
            raise ValueError(
                "Learning topic is no longer eligible."
            )

        if (
            job["topic_id"] is not None
            and job["topic_id"] != topic_id
        ):
            raise ValueError(
                "Selected topic does not match discovery job."
            )

        # Prevent duplicate initial video assignments
        cursor.execute(
            """
            SELECT id
            FROM learning_resources
            WHERE topic_id = %s
                AND is_required = TRUE
            FOR UPDATE
            """,
            (topic_id,),
        )

        if cursor.fetchall():
            raise ValueError(
                "A required resource is already assigned."
            )

        # Determine next resource position
        cursor.execute(
            """
            SELECT COALESCE(MAX(position), 0) + 1
                AS next_position
            FROM learning_resources
            WHERE topic_id = %s
            """,
            (topic_id,),
        )

        position = cursor.fetchone()["next_position"]

        required_video = selection["required_video"]

        if (
            required_video["resource_type"] != "video"
            or not required_video["is_required"]
        ):
            raise ValueError(
                "Primary resource must be a required video."
            )

        additional_resources = selection[
            "additional_resources"
        ]

        if any(
            resource["is_required"]
            for resource in additional_resources
        ):
            raise ValueError(
                "Additional resources must remain optional."
            )

        resources = [
            required_video,
            *additional_resources,
        ]

        required_resource_id = None
        additional_resource_ids = []

        # Save all selected resources
        for index, resource in enumerate(resources):

            cursor.execute(
                """
                SELECT id
                FROM learning_resources
                WHERE topic_id = %s
                    AND resource_url = %s
                """,
                (
                    topic_id,
                    resource["resource_url"],
                ),
            )

            existing = cursor.fetchone()

            if existing:
                if index == 0:
                    raise ValueError(
                        "Required video already exists."
                    )

                additional_resource_ids.append(
                    existing["id"]
                )

                continue

            cursor.execute(
                """
                INSERT INTO learning_resources (
                    topic_id,
                    title,
                    description,
                    source_name,
                    resource_url,
                    thumbnail_url,
                    resource_type,
                    duration_minutes,
                    recommendation_reason,
                    is_required,
                    assigned_by,
                    assignment_reason,
                    position
                )
                VALUES (
                    %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s,
                    %s, %s, %s
                )
                """,
                (
                    topic_id,
                    resource["title"],
                    resource.get("description"),
                    resource.get("source_name"),
                    resource["resource_url"],
                    resource.get("thumbnail_url"),
                    resource["resource_type"],
                    resource.get("duration_minutes"),
                    resource.get("recommendation_reason"),
                    resource["is_required"],
                    "learning_assistant",
                    resource["assignment_reason"],
                    position,
                ),
            )

            resource_id = cursor.lastrowid

            if index == 0:
                required_resource_id = resource_id
            else:
                additional_resource_ids.append(
                    resource_id
                )

            position += 1

        # Complete discovery job in the same transaction
        cursor.execute(
            """
            UPDATE learning_resource_jobs

            SET status = 'completed',
                topic_id = %s,
                resource_id = %s,
                current_stage = 'completed',
                progress_message =
                    'Your next learning resource is ready.',
                selection_reason = %s,
                completed_at = CURRENT_TIMESTAMP

            WHERE id = %s
                AND status = 'running'
            """,
            (
                topic_id,
                required_resource_id,
                selection["selection_reason"],
                job_id,
            ),
        )

        if cursor.rowcount != 1:
            raise RuntimeError(
                "Unable to complete resource discovery job."
            )

        # Commit all changes together
        connection.commit()

        return {
            "resource_id": required_resource_id,
            "additional_resource_ids": (
                additional_resource_ids
            ),
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()