from app.database import get_connection


# Assemble the learner's educational context
def get_learning_context(learner_id: int):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        # Original learner profile
        cursor.execute(
            """
            SELECT
                display_name,
                background,
                technical_knowledge,
                career_objectives,
                areas_of_interest,
                project_ambitions,
                learning_preferences,
                learning_challenges
            FROM learning_profiles
            WHERE id = %s
            """,
            (learner_id,),
        )

        profile = cursor.fetchone()

        if profile is None:
            raise ValueError("Learner not found.")

        # Cumulative educational summary
        cursor.execute(
            """
            SELECT *
            FROM learner_education_summary
            WHERE learner_id = %s
            """,
            (learner_id,),
        )

        education_summary = cursor.fetchone()

        # Recorded competencies
        cursor.execute(
            """
            SELECT
                title,
                description,
                category,
                proficiency,
                assessment_summary
            FROM learner_competencies
            WHERE learner_id = %s
            ORDER BY category, title
            """,
            (learner_id,),
        )

        competencies = cursor.fetchall()

        # Completed curriculum levels
        cursor.execute(
            """
            SELECT
                cl.level_number,
                cl.title,
                cl.description,
                cl.learning_objectives,
                cp.title AS project_title,
                cp.description AS project_description
            FROM curriculum_levels cl
            JOIN curricula c
                ON c.id = cl.curriculum_id
            LEFT JOIN curriculum_projects cp
                ON cp.level_id = cl.id
            WHERE c.learner_id = %s
            AND cl.status = 'completed'
            ORDER BY cl.level_number
            """,
            (learner_id,),
        )

        completed_levels = cursor.fetchall()

        # Recent learning diary entries
        cursor.execute(
            """
            SELECT *
            FROM learning_diary
            WHERE learner_id = %s
            ORDER BY created_at DESC, id DESC
            LIMIT 5
            """,
            (learner_id,),
        )

        recent_diary = cursor.fetchall()

        return {
            "profile": profile,
            "education_summary": education_summary,
            "competencies": competencies,
            "completed_levels": completed_levels,
            "recent_diary": recent_diary,
        }

    finally:
        cursor.close()
        connection.close()