
import sqlite3

DATABASE_PATH = "api_testing_agent.db"


def migrate_database():
    connection = sqlite3.connect(DATABASE_PATH)

    try:
        columns = [
            row[1]
            for row in connection.execute(
                "PRAGMA table_info(test_runs)"
            ).fetchall()
        ]

        if "results" not in columns:
            connection.execute(
                "ALTER TABLE test_runs ADD COLUMN results JSON"
            )
            connection.commit()
            print("Migration successful: results column added.")
        else:
            print("Migration skipped: results column already exists.")

    finally:
        connection.close()


if __name__ == "__main__":
    migrate_database()
