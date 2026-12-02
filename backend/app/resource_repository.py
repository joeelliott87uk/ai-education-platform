from app.database import get_connection


# Retrieve all resources assigned to a topic
def get_topic_resources(topic_id: int):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT *
            FROM learning_resources
            WHERE topic_id = %s
            ORDER BY position, id
            """,
            (topic_id,),
        )

        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


# Retrieve an individual learning resource
def get_resource(resource_id: int):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT *
            FROM learning_resources
            WHERE id = %s
            """,
            (resource_id,),
        )

        return cursor.fetchone()

    finally:
        cursor.close()
        connection.close()


# Retrieve outstanding resources for a learner
def get_outstanding_resources(learner_id: int):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT
                lr.*,
                ct.title AS topic_title,
                cl.level_number,
                cl.title AS level_title

            FROM learning_resources lr

            JOIN curriculum_topics ct
                ON lr.topic_id = ct.id

            JOIN curriculum_levels cl
                ON ct.level_id = cl.id

            JOIN curricula c
                ON cl.curriculum_id = c.id

            WHERE c.learner_id = %s
                AND c.status = 'active'
                AND cl.status IN ('available', 'in_progress')
                AND lr.status IN ('assigned', 'in_progress')

            ORDER BY
                lr.is_required DESC,
                cl.level_number,
                ct.position,
                lr.position
            """,
            (learner_id,),
        )

        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


# Assign a verified educational resource
def create_resource(topic_id: int, resource: dict):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        connection.start_transaction()

        # Lock the topic to prevent concurrent duplicate assignments
        cursor.execute(
            """
            SELECT id
            FROM curriculum_topics
            WHERE id = %s
            FOR UPDATE
            """,
            (topic_id,),
        )

        if cursor.fetchone() is None:
            raise ValueError("Learning topic not found.")

        # Prevent duplicate resources for the same topic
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
            connection.commit()
            return existing["id"]

        # Determine the next resource position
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

        # Save the resource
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
                resource.get("is_required", False),
                "learning_assistant",
                resource.get(
                    "assignment_reason",
                    "curriculum",
                ),
                position,
            ),
        )

        resource_id = cursor.lastrowid

        connection.commit()

        return resource_id

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


# Mark a resource as started
def start_resource(resource_id: int):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            UPDATE learning_resources

            SET status = 'in_progress',
                started_at = COALESCE(
                    started_at,
                    CURRENT_TIMESTAMP
                )

            WHERE id = %s
                AND status = 'assigned'
            """,
            (resource_id,),
        )

        changed = cursor.rowcount > 0

        connection.commit()

        return changed

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


# Mark a resource as completed
def complete_resource(resource_id: int):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            UPDATE learning_resources

            SET status = 'completed',
                started_at = COALESCE(
                    started_at,
                    CURRENT_TIMESTAMP
                ),
                completed_at = CURRENT_TIMESTAMP

            WHERE id = %s
                AND status IN ('assigned', 'in_progress')
            """,
            (resource_id,),
        )

        changed = cursor.rowcount > 0

        connection.commit()

        return changed

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


# Skip optional educational material
def skip_resource(resource_id: int):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            UPDATE learning_resources

            SET status = 'skipped'

            WHERE id = %s
                AND is_required = FALSE
                AND status IN ('assigned', 'in_progress')
            """,
            (resource_id,),
        )

        changed = cursor.rowcount > 0

        connection.commit()

        return changed

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()