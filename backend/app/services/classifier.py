from dataclasses import dataclass


@dataclass(frozen=True)
class ClassificationResult:
    category: str
    confidence: float
    matched_keywords: list[str]


CATEGORY_KEYWORDS: dict[str, tuple[str, ...]] = {
    "Billing": (
        "charged twice",
        "duplicate charge",
        "charge",
        "charged",
        "payment",
        "invoice",
        "refund",
        "billing",
        "credit card",
    ),
    "Account": (
        "password",
        "login",
        "sign in",
        "account locked",
        "reset",
        "verification email",
        "verify email",
    ),
    "Bug Report": (
        "bug",
        "crash",
        "crashes",
        "error",
        "broken",
        "not working",
        "freeze",
        "freezes",
    ),
    "Feature Request": (
        "feature request",
        "please add",
        "would like",
        "improvement",
        "support for",
    ),
    "Security": (
        "security breach",
        "data leak",
        "hacked",
        "unauthorized",
        "suspicious login",
        "stolen account",
    ),
    "Subscription": (
        "cancel subscription",
        "upgrade plan",
        "downgrade plan",
        "renewal",
        "renew subscription",
        "subscription",
    ),
    "Technical Issue": (
        "upload",
        "download",
        "sync",
        "export",
        "import",
        "connection",
        "slow",
    ),
}


def classify_ticket(
    title: str,
    description: str,
) -> ClassificationResult:
    text = f"{title} {description}".lower()

    category_results: list[
        tuple[str, int, list[str]]
    ] = []

    for category, keywords in CATEGORY_KEYWORDS.items():
        matched_keywords = [
            keyword
            for keyword in keywords
            if keyword in text
        ]

        score = sum(
            2 if " " in keyword else 1
            for keyword in matched_keywords
        )

        category_results.append(
            (
                category,
                score,
                matched_keywords,
            )
        )

    category_results.sort(
        key=lambda result: result[1],
        reverse=True,
    )

    best_category, best_score, best_matches = (
        category_results[0]
    )

    if best_score == 0:
        return ClassificationResult(
            category="General Question",
            confidence=0.35,
            matched_keywords=[],
        )

    second_score = (
        category_results[1][1]
        if len(category_results) > 1
        else 0
    )

    score_margin = best_score - second_score

    confidence = min(
        0.55
        + best_score * 0.07
        + max(score_margin, 0) * 0.03,
        0.95,
    )

    return ClassificationResult(
        category=best_category,
        confidence=round(confidence, 2),
        matched_keywords=best_matches,
    )