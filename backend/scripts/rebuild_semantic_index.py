from app.db.session import SessionLocal
from app.services.semantic.indexer import (
    index_all,
)


def main() -> None:
    db = SessionLocal()

    try:
        result = index_all(db)

        print("Semantic index rebuilt.")

        print(
            "Knowledge articles:",
            result.knowledge_count,
        )

        print(
            "Tickets:",
            result.ticket_count,
        )
    finally:
        db.close()


if __name__ == "__main__":
    main()
