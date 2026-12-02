from fastapi import APIRouter, HTTPException

from app.database import get_connection


router = APIRouter(
    prefix="/projects",
    tags=["Projects"],
)


@router.get("/")
def get_projects():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT id, name, description, created_at
            FROM projects
            ORDER BY created_at DESC
            """
        )

        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


@router.get("/{project_id}/plan")
def get_project_plan(project_id: int):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT id, name, description
            FROM projects
            WHERE id = %s
            """,
            (project_id,),
        )

        project = cursor.fetchone()

        if not project:
            raise HTTPException(
                status_code=404,
                detail="Project not found",
            )

        cursor.execute(
            """
            SELECT id, version, content,
                   status, created_at
            FROM plans
            WHERE project_id = %s
            AND status = 'active'
            """,
            (project_id,),
        )

        plan = cursor.fetchone()

        if not plan:
            raise HTTPException(
                status_code=404,
                detail="No active plan found",
            )

        cursor.execute(
            """
            SELECT id, title, description,
                   position, completion_criteria,
                   status
            FROM stages
            WHERE plan_id = %s
            ORDER BY position
            """,
            (plan["id"],),
        )

        stages = cursor.fetchall()

        return {
            "project": project,
            "plan": plan,
            "stages": stages,
        }

    finally:
        cursor.close()
        connection.close()
