from pathlib import Path

from app.database import get_connection


def initialise_database():
    schema_path = (
        Path(__file__).resolve().parent.parent
        / "sql"
        / "schema.sql"
    )

    schema = schema_path.read_text(encoding="utf-8")

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(schema)

        for result in cursor:
            pass

        while cursor.nextset():
            pass

        connection.commit()

        print("Database initialised successfully.")

        cursor.execute("SHOW TABLES")

        for table in cursor.fetchall():
            print(f"Table created or verified: {table[0]}")

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    initialise_database()
