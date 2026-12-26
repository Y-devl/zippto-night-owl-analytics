
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

DB_PATH = ROOT / "data" / "processed" / "zippto_analysis.db"
SQL_PATH = ROOT / "sql" / "m3_business_questions.sql"


def main():
    if not DB_PATH.exists():
        raise FileNotFoundError("SQLite database not found.")

    if not SQL_PATH.exists():
        raise FileNotFoundError("M3 SQL file not found.")

    sql_text = SQL_PATH.read_text(encoding="utf-8")

    # Split SQL statements and remove comment-only lines
    statements = []

    for statement in sql_text.split(";"):
        clean_lines = [
            line for line in statement.splitlines()
            if line.strip() and not line.strip().startswith("--")
        ]

        clean_statement = "\n".join(clean_lines).strip()

        if clean_statement:
            statements.append(clean_statement)

    success_count = 0
    error_count = 0

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()

        print("=" * 65)
        print("ZIPPTO NIGHT OWL - M3 SQL RESULTS")
        print("=" * 65)

        for number, statement in enumerate(statements, start=1):
            print(f"\nQUERY {number}")
            print("-" * 65)

            try:
                cursor.execute(statement)
                rows = cursor.fetchall()

                if cursor.description:
                    columns = [
                        description[0]
                        for description in cursor.description
                    ]

                    print(" | ".join(columns))

                    for row in rows:
                        print(" | ".join(str(value) for value in row))

                success_count += 1

            except Exception as error:
                error_count += 1
                print("ERROR:", error)

    print("\n" + "=" * 65)
    print("SQL EXECUTION SUMMARY")
    print("=" * 65)
    print(f"Total queries: {len(statements)}")
    print(f"Successful: {success_count}")
    print(f"Failed: {error_count}")


if __name__ == "__main__":
    main()
