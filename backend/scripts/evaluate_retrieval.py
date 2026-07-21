import json
from pathlib import Path

from sqlalchemy import select

from app.db.session import SessionLocal
from app.models.knowledge_article import (
    KnowledgeArticle,
)
from app.services.retriever import (
    retrieve_articles_tfidf,
)
from app.services.semantic.hybrid import (
    retrieve_articles_hybrid,
)
from app.services.semantic.retriever import (
    retrieve_articles_semantic,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]

EVALUATION_PATH = PROJECT_ROOT / "sample_data" / "retrieval_evaluation.json"


def reciprocal_rank(
    expected_id: int,
    result_ids: list[int],
) -> float:
    try:
        rank = result_ids.index(expected_id) + 1
    except ValueError:
        return 0.0

    return 1.0 / rank


def main() -> None:
    cases = json.loads(EVALUATION_PATH.read_text(encoding="utf-8"))

    db = SessionLocal()

    try:
        articles = list(
            db.scalars(
                select(KnowledgeArticle)
                .where(KnowledgeArticle.is_active.is_(True))
                .order_by(KnowledgeArticle.id.asc())
            ).all()
        )

        article_by_slug = {article.slug: article for article in articles}

        totals = {
            "tfidf": 0.0,
            "semantic": 0.0,
            "hybrid": 0.0,
        }

        hit_at_one = {
            "tfidf": 0,
            "semantic": 0,
            "hybrid": 0,
        }

        for case in cases:
            query = case["query"]

            expected = article_by_slug[case["expected_slug"]]

            tfidf = retrieve_articles_tfidf(
                query=query,
                articles=articles,
                top_k=5,
                min_score=0.0,
            )

            semantic = retrieve_articles_semantic(
                query=query,
                top_k=5,
            )

            hybrid = retrieve_articles_hybrid(
                query=query,
                articles=articles,
                top_k=5,
                min_keyword_score=0.0,
            ).candidates

            result_sets = {
                "tfidf": [item.article_id for item in tfidf],
                "semantic": [item.article_id for item in semantic],
                "hybrid": [item.article_id for item in hybrid],
            }

            print()
            print("Query:", query)
            print(
                "Expected:",
                expected.title,
            )

            for method, ids in result_sets.items():
                rr = reciprocal_rank(
                    expected.id,
                    ids,
                )

                totals[method] += rr

                if ids and ids[0] == expected.id:
                    hit_at_one[method] += 1

                print(
                    f"{method:8}",
                    "IDs:",
                    ids,
                    "RR:",
                    round(rr, 3),
                )

        count = len(cases)

        print()
        print("Evaluation summary")
        print("-" * 50)

        for method in totals:
            mrr = totals[method] / count

            accuracy = hit_at_one[method] / count

            print(
                f"{method:8}",
                f"Hit@1={accuracy:.3f}",
                f"MRR={mrr:.3f}",
            )

    finally:
        db.close()


if __name__ == "__main__":
    main()
