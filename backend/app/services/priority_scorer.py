from dataclasses import dataclass


@dataclass(frozen=True)
class PriorityResult:
    priority: str
    score: int
    reasons: list[str]


URGENT_SIGNALS: dict[str, int] = {
    "security breach": 60,
    "data leak": 60,
    "data loss": 60,
    "production down": 60,
    "hacked": 55,
    "unauthorized access": 50,
    "all users": 45,
}


HIGH_SIGNALS: dict[str, int] = {
    "charged twice": 30,
    "duplicate charge": 30,
    "cannot login": 25,
    "can't login": 25,
    "account locked": 25,
    "payment failed": 25,
    "cannot access": 20,
    "crash": 20,
    "urgent": 20,
    "multiple users": 20,
}


LOW_SIGNALS: dict[str, int] = {
    "feature request": -15,
    "suggestion": -10,
    "minor": -10,
    "cosmetic": -15,
}


CATEGORY_BONUSES: dict[str, int] = {
    "Security": 25,
    "Billing": 10,
    "Bug Report": 10,
    "Account": 5,
}


def score_priority(
    title: str,
    description: str,
    category: str,
) -> PriorityResult:
    text = f"{title} {description}".lower()

    score = 20
    reasons: list[str] = []

    for signal, points in URGENT_SIGNALS.items():
        if signal in text:
            score += points
            reasons.append(
                f"Urgent signal '{signal}': +{points}"
            )

    for signal, points in HIGH_SIGNALS.items():
        if signal in text:
            score += points
            reasons.append(
                f"High-impact signal '{signal}': +{points}"
            )

    for signal, points in LOW_SIGNALS.items():
        if signal in text:
            score += points
            reasons.append(
                f"Low-impact signal '{signal}': {points}"
            )

    category_bonus = CATEGORY_BONUSES.get(
        category,
        0,
    )

    if category_bonus:
        score += category_bonus
        reasons.append(
            f"Category risk '{category}': "
            f"+{category_bonus}"
        )

    score = max(
        0,
        min(score, 100),
    )

    if score >= 70:
        priority = "urgent"
    elif score >= 45:
        priority = "high"
    elif score >= 20:
        priority = "medium"
    else:
        priority = "low"

    if not reasons:
        reasons.append(
            "No high-risk or low-risk signals found"
        )

    return PriorityResult(
        priority=priority,
        score=score,
        reasons=reasons,
    )