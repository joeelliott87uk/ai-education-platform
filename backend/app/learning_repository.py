from app.database import get_connection


# Learner profile fields
PROFILE_FIELDS = (
    "display_name",
    "profile_image_path",
    "background",
    "technical_knowledge",
    "career_objectives",
    "areas_of_interest",
    "project_ambitions",
    "learning_preferences",
    "learning_challenges",
)


# Retrieve all learners
def get_learners():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT * FROM learning_profiles ORDER BY display_name"
        )
        return cursor.fetchall()
    finally:
        cursor.close()
        connection.close()


# Retrieve individual learner
def get_learner(learner_id):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT * FROM learning_profiles WHERE id = %s",
            (learner_id,),
        )
        return cursor.fetchone()
    finally:
        cursor.close()
        connection.close()


# Create learner
def create_learner(profile):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        columns = ", ".join(PROFILE_FIELDS)
        placeholders = ", ".join(["%s"] * len(PROFILE_FIELDS))
        values = tuple(profile.get(field) for field in PROFILE_FIELDS)

        cursor.execute(
            f"INSERT INTO learning_profiles ({columns}) "
            f"VALUES ({placeholders})",
            values,
        )

        connection.commit()
        return cursor.lastrowid
    finally:
        cursor.close()
        connection.close()


# Update learner
def update_learner(learner_id, profile):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        assignments = ", ".join(
            f"{field} = %s" for field in PROFILE_FIELDS
        )
        values = tuple(profile.get(field) for field in PROFILE_FIELDS)

        cursor.execute(
            f"UPDATE learning_profiles SET {assignments} WHERE id = %s",
            (*values, learner_id),
        )

        connection.commit()
    finally:
        cursor.close()
        connection.close()


# Delete learner
def delete_learner(learner_id):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "DELETE FROM learning_profiles WHERE id = %s",
            (learner_id,),
        )

        connection.commit()
        return cursor.rowcount > 0
    finally:
        cursor.close()
        connection.close()

# Retrieve the active learner
def get_selected_learner():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT selected_learner_id
            FROM academy_settings
            WHERE id = 1
            """
        )

        result = cursor.fetchone()

        return result["selected_learner_id"] if result else None

    finally:
        cursor.close()
        connection.close()


# Persist the active learner
def set_selected_learner(learner_id: int | None):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO academy_settings (id, selected_learner_id)
            VALUES (1, %s)
            ON DUPLICATE KEY UPDATE selected_learner_id = %s
            """,
            (learner_id, learner_id),
        )

        connection.commit()

    finally:
        cursor.close()
        connection.close()        