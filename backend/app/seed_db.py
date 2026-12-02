import re
from pathlib import Path

from app.database import get_connection


def extract_stages(content):
    stages = []

    pattern = (
        r"^### Stage (\d+) — (.+?)\n"
        r"(.*?)(?=^### Stage \d+|^## |\Z)"
    )

    matches = re.finditer(
        pattern,
        content,
        re.MULTILINE | re.DOTALL,
    )

    for match in matches:
        position = int(match.group(1))
        title = match.group(2).strip()
        body = match.group(3).strip()

        description, separator, criteria = body.partition(
            "Completion criteria:"
        )

        if not separator:
            raise ValueError(
                f"Missing completion criteria: {title}"
            )

        stages.append(
            (
                position,
                title,
                description.replace(
                    "Objectives:", "", 1
                ).strip(),
                criteria.strip(),
            )
        )

    if [stage[0] for stage in stages] != list(range(1, 10)):
        raise ValueError(
            "Expected nine ordered development stages."
        )

    return stages


def seed_database():
    backend_path = Path(__file__).resolve().parents[1]
    project_path = str(backend_path.parent)

    plan_path = (
        backend_path / "data" / "ai_workshop_plan.md"
    )

    content = plan_path.read_text(encoding="utf-8")
    stages = extract_stages(content)

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "SELECT id FROM projects WHERE local_path = %s",
            (project_path,),
        )

        project = cursor.fetchone()

        if project:
            project_id = project[0]
        else:
            cursor.execute(
                """
                INSERT INTO projects
                    (name, description, local_path)
                VALUES (%s, %s, %s)
                """,
                (
                    "AI Workshop",
                    "An AI-powered engineering and mentoring environment.",
                    project_path,
                ),
            )

            project_id = cursor.lastrowid

        cursor.execute(
            """
            SELECT id FROM plans
            WHERE project_id = %s
            """,
            (project_id,),
        )

        existing_plans = cursor.fetchall()

        if existing_plans:
            print("Project already has a plan.")
            print("Existing plans remain unchanged.")
            return

        cursor.execute(
            """
            INSERT INTO plans
                (project_id, version, content, status)
            VALUES (%s, %s, %s, %s)
            """,
            (project_id, 1, content, "active"),
        )

        plan_id = cursor.lastrowid

        for position, title, description, criteria in stages:
            status = (
                "in_progress"
                if position == 1
                else "pending"
            )

            cursor.execute(
                """
                INSERT INTO stages
                    (
                        plan_id,
                        title,
                        description,
                        position,
                        completion_criteria,
                        status
                    )
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    plan_id,
                    title,
                    description,
                    position,
                    criteria,
                    status,
                ),
            )

            print(f"Stage {position}: {title}")

        connection.commit()

        print("Project plan imported successfully.")
        print(f"Project ID: {project_id}")
        print(f"Plan ID: {plan_id}")
        print(f"Stages imported: {len(stages)}")

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    seed_database()
