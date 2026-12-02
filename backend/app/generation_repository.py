from app.database import get_connection


# Create a persistent generation job
def create_generation_job(
    learner_id: int,
    generation_type: str = "initial",
):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO curriculum_generation_jobs (
                learner_id,
                generation_type,
                status,
                progress_percentage,
                progress_message
            )
            VALUES (%s, %s, 'pending', 0, %s)
            """,
            (
                learner_id,
                generation_type,
                "Preparing curriculum generation...",
            ),
        )

        connection.commit()
        return cursor.lastrowid

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


# Retrieve generation job
def get_generation_job(job_id: int):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT *
            FROM curriculum_generation_jobs
            WHERE id = %s
            """,
            (job_id,),
        )

        return cursor.fetchone()

    finally:
        cursor.close()
        connection.close()


# Retrieve active generation job
def get_active_generation_job(learner_id: int):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT *
            FROM curriculum_generation_jobs
            WHERE learner_id = %s
            AND status IN ('pending', 'running')
            """,
            (learner_id,),
        )

        return cursor.fetchone()

    finally:
        cursor.close()
        connection.close()


# Update generation progress
def update_generation_progress(
    job_id: int,
    stage: str,
    percentage: int,
    message: str,
    eta: int | None = None,
):
    if not 0 <= percentage <= 99:
        raise ValueError("Invalid generation progress.")

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            UPDATE curriculum_generation_jobs
            SET
                status = 'running',
                current_stage = %s,
                progress_percentage = %s,
                progress_message = %s,
                estimated_seconds_remaining = %s,
                started_at = COALESCE(
                    started_at, CURRENT_TIMESTAMP
                )
            WHERE id = %s
            AND status IN ('pending', 'running')
            """,
            (stage, percentage, message, eta, job_id),
        )

        if cursor.rowcount == 0:
            raise ValueError("Generation job is not active.")

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()

# Mark curriculum generation as completed
def complete_generation_job(
    job_id: int,
    curriculum_id: int,
):
    connection = get_connection()
    cursor = connection.cursor()

    try:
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
            AND status = 'running'
            """,
            (curriculum_id, job_id),
        )

        if cursor.rowcount != 1:
            raise ValueError("Generation job is not running.")

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


# Record generation failure
def fail_generation_job(
    job_id: int,
    error_message: str,
):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            UPDATE curriculum_generation_jobs
            SET
                status = 'failed',
                progress_message = 'Curriculum generation failed.',
                error_message = %s,
                estimated_seconds_remaining = NULL,
                completed_at = CURRENT_TIMESTAMP
            WHERE id = %s
            AND status IN ('pending', 'running')
            """,
            (error_message, job_id),
        )

        connection.commit()

    finally:
        cursor.close()
        connection.close()


# Recover interrupted jobs after backend restart
def recover_interrupted_jobs():
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            UPDATE curriculum_generation_jobs
            SET
                status = 'interrupted',
                progress_message = 'Generation was interrupted.',
                estimated_seconds_remaining = NULL,
                completed_at = CURRENT_TIMESTAMP
            WHERE status IN ('pending', 'running')
            """
        )

        connection.commit()

        return cursor.rowcount

    finally:
        cursor.close()
        connection.close()

# Atomically claim a pending generation job
def claim_generation_job(job_id: int):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            UPDATE curriculum_generation_jobs
            SET
                status = 'running',
                started_at = CURRENT_TIMESTAMP,
                current_stage = 'eligibility',
                progress_percentage = 5,
                progress_message = 'Checking curriculum eligibility...'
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