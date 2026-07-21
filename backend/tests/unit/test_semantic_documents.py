from app.models.knowledge_article import (
    KnowledgeArticle,
)
from app.services.semantic.documents import (
    build_knowledge_document,
)


def test_knowledge_document_contains_retrieval_context() -> None:
    article = KnowledgeArticle(
        id=1,
        slug="duplicate-charge",
        title="Duplicate Charge Policy",
        summary=("Investigate duplicate subscription charges."),
        content=("Check the invoice and payment method."),
        category="Billing",
        source_file=("duplicate_charge.md"),
        is_active=True,
    )

    document = build_knowledge_document(article)

    assert "Duplicate Charge Policy" in document

    assert "Billing" in document

    assert "Investigate duplicate" in document

    assert "Check the invoice" in document
