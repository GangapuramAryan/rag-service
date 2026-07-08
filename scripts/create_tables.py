"""Dev helper: create all tables in the configured database.

Run it from the project root:  python -m scripts.create_tables

For local SQLite this is a quick way to see the schema come to life. Once we
move to PostgreSQL we'll switch to Alembic for versioned migrations, but this
stays handy for a throwaway local database.
"""

from app.db.base import Base
from app.db.session import engine

# Importing app.models registers all four tables on Base.metadata.
import app.models  # noqa: F401


def main() -> None:
    Base.metadata.create_all(bind=engine)
    print("Tables created:")
    for table_name in Base.metadata.tables:
        print(f"  - {table_name}")


if __name__ == "__main__":
    main()
