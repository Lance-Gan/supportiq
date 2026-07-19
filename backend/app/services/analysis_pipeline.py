from dataclasses import dataclass
from datetime import UTC, datetime

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models.knowledge_article import (
    KnowledgeArticle,
)
from app.models.retrieved_article import (
    RetrievedArticle,
)
from app.models.ticket import Ticket
from app.models.ticket_analysis import (
    TicketAnalysis,
)
from app.services.analyzer import (
    analyze_ticket_text,
    apply_analysis_to_ticket,
)
from app.services.missing_information import (
    detect_missing_information,
)
from app.services.response_generator import (
    generate_suggested_reply,
)
from app.services.retriever import (
    RetrievalCandidate,
    retrieve_articles_tfidf,
)


ANALYSIS_VERSION = "rules-tfidf-v1"


class KnowledgeBaseEmptyError(
    RuntimeError
):
    pass


@dataclass(frozen=True)
class FullAnalysisResult:
    ticket: Ticket
    analysis_record: TicketAnalysis
    related_articles: list[
        RetrievalCandidate
    ]


def run_full_analysis(
    db: Session,
    ticket: Ticket,
    top_k: int = 3,
    min_score: float = 0.01,
) -> FullAnalysisResult:
    try:
        text_analysis = analyze_ticket_text(
            title=ticket.title,
            description=ticket.description,
        )

        apply_analysis_to_ticket(
            ticket=ticket,
            analysis=text_analysis,
        )

        article_statement = (
            select(KnowledgeArticle)
            .where(
                KnowledgeArticle
                .is_active
                .is_(True)
            )
            .order_by(
                KnowledgeArticle.id.asc()
            )
        )

        knowledge_articles = list(
            db.scalars(
                article_statement
            ).all()
        )

        if not knowledge_articles:
            raise KnowledgeBaseEmptyError(
                "Knowledge base is empty."
            )

        query_text = (
            f"{ticket.title}\n"
            f"{ticket.description}"
        )

        retrieval_candidates = (
            retrieve_articles_tfidf(
                query=query_text,
                articles=knowledge_articles,
                top_k=top_k,
                min_score=min_score,
            )
        )

        db.execute(
            delete(RetrievedArticle).where(
                RetrievedArticle.ticket_id
                == ticket.id,
                RetrievedArticle
                .retrieval_method
                == "tfidf",
            )
        )

        for candidate in retrieval_candidates:
            retrieval_record = (
                RetrievedArticle(
                    ticket_id=ticket.id,
                    article_id=(
                        candidate.article_id
                    ),
                    retrieval_method="tfidf",
                    similarity_score=(
                        candidate
                        .similarity_score
                    ),
                    rank_position=(
                        candidate
                        .rank_position
                    ),
                    query_text=query_text,
                )
            )

            db.add(retrieval_record)

        article_by_id = {
            article.id: article
            for article
            in knowledge_articles
        }

        ranked_articles = [
            article_by_id[
                candidate.article_id
            ]
            for candidate
            in retrieval_candidates
            if candidate.article_id
            in article_by_id
        ]

        missing_information = (
            detect_missing_information(
                title=ticket.title,
                description=(
                    ticket.description
                ),
                category=(
                    text_analysis.category
                ),
            )
        )

        suggested_reply = (
            generate_suggested_reply(
                category=(
                    text_analysis.category
                ),
                priority=(
                    text_analysis.priority
                ),
                articles=ranked_articles,
                missing_information=(
                    missing_information.items
                ),
            )
        )

        now = datetime.now(
            UTC
        ).replace(
            tzinfo=None
        )

        analysis_statement = select(
            TicketAnalysis
        ).where(
            TicketAnalysis.ticket_id
            == ticket.id
        )

        analysis_record = db.scalar(
            analysis_statement
        )

        if analysis_record is None:
            analysis_record = TicketAnalysis(
                ticket_id=ticket.id,
                predicted_category=(
                    text_analysis.category
                ),
                predicted_priority=(
                    text_analysis.priority
                ),
                confidence_score=(
                    text_analysis
                    .category_confidence
                ),
                priority_score=(
                    text_analysis
                    .priority_score
                ),
                missing_information=(
                    missing_information.items
                ),
                completeness_score=(
                    missing_information
                    .completeness_score
                ),
                suggested_reply=(
                    suggested_reply
                ),
                retrieval_method="tfidf",
                retrieved_article_count=(
                    len(
                        retrieval_candidates
                    )
                ),
                analysis_version=(
                    ANALYSIS_VERSION
                ),
                analyzed_at=now,
            )

            db.add(
                analysis_record
            )

        else:
            analysis_record.predicted_category = (
                text_analysis.category
            )

            analysis_record.predicted_priority = (
                text_analysis.priority
            )

            analysis_record.confidence_score = (
                text_analysis
                .category_confidence
            )

            analysis_record.priority_score = (
                text_analysis
                .priority_score
            )

            analysis_record.missing_information = (
                missing_information.items
            )

            analysis_record.completeness_score = (
                missing_information
                .completeness_score
            )

            analysis_record.suggested_reply = (
                suggested_reply
            )

            analysis_record.retrieval_method = (
                "tfidf"
            )

            analysis_record.retrieved_article_count = (
                len(
                    retrieval_candidates
                )
            )

            analysis_record.analysis_version = (
                ANALYSIS_VERSION
            )

            analysis_record.analyzed_at = now

        db.commit()

        db.refresh(ticket)
        db.refresh(analysis_record)

        return FullAnalysisResult(
            ticket=ticket,
            analysis_record=(
                analysis_record
            ),
            related_articles=(
                retrieval_candidates
            ),
        )

    except Exception:
        db.rollback()
        raise