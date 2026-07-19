import argparse
import json
from pathlib import Path
from typing import Any

from sqlalchemy import delete, select

from app.db.session import SessionLocal
from app.models.knowledge_article import (
    KnowledgeArticle,
)
from app.models.retrieved_article import (
    RetrievedArticle,
)


PROJECT_ROOT = Path(
    __file__
).resolve().parents[2]

KNOWLEDGE_BASE_DIRECTORY = (
    PROJECT_ROOT
    / "sample_data"
    / "knowledge_base"
)

MANIFEST_PATH = (
    KNOWLEDGE_BASE_DIRECTORY
    / "manifest.json"
)


def load_manifest() -> list[dict[str, Any]]:
    raw_content = MANIFEST_PATH.read_text(
        encoding="utf-8",
    )

    data = json.loads(raw_content)

    if not isinstance(data, list):
        raise ValueError(
            "Knowledge manifest must be a list."
        )

    return data


def read_article_content(
    source_file: str,
) -> str:
    article_path = (
        KNOWLEDGE_BASE_DIRECTORY
        / source_file
    )

    if not article_path.exists():
        raise FileNotFoundError(
            f"Article file not found: "
            f"{article_path}"
        )

    content = article_path.read_text(
        encoding="utf-8",
    ).strip()

    if not content:
        raise ValueError(
            f"Article file is empty: "
            f"{source_file}"
        )

    return content


def seed_knowledge_base(
    clear_existing: bool,
) -> None:
    db = SessionLocal()

    try:
        if clear_existing:
            db.execute(
                delete(RetrievedArticle)
            )

            db.execute(
                delete(KnowledgeArticle)
            )

            db.commit()

            print(
                "Existing knowledge articles "
                "and retrieval records deleted."
            )

        manifest = load_manifest()

        inserted_count = 0
        updated_count = 0

        for item in manifest:
            content = read_article_content(
                item["source_file"]
            )

            statement = select(
                KnowledgeArticle
            ).where(
                KnowledgeArticle.slug
                == item["slug"]
            )

            existing_article = db.scalar(
                statement
            )

            if existing_article is None:
                article = KnowledgeArticle(
                    slug=item["slug"],
                    title=item["title"],
                    summary=item["summary"],
                    content=content,
                    category=item["category"],
                    source_file=(
                        item["source_file"]
                    ),
                    is_active=item.get(
                        "is_active",
                        True,
                    ),
                )

                db.add(article)
                inserted_count += 1

            else:
                existing_article.title = (
                    item["title"]
                )

                existing_article.summary = (
                    item["summary"]
                )

                existing_article.content = (
                    content
                )

                existing_article.category = (
                    item["category"]
                )

                existing_article.source_file = (
                    item["source_file"]
                )

                existing_article.is_active = (
                    item.get(
                        "is_active",
                        True,
                    )
                )

                updated_count += 1

        db.commit()

        print(
            f"Inserted {inserted_count} "
            f"knowledge articles."
        )

        print(
            f"Updated {updated_count} "
            f"knowledge articles."
        )

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Import SupportIQ knowledge "
            "base articles."
        )
    )

    parser.add_argument(
        "--clear",
        action="store_true",
        help=(
            "Delete existing knowledge "
            "articles before importing."
        ),
    )

    arguments = parser.parse_args()

    seed_knowledge_base(
        clear_existing=arguments.clear,
    )


if __name__ == "__main__":
    main()