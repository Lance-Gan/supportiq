import re
from collections.abc import Sequence

from app.models.knowledge_article import (
    KnowledgeArticle,
)


NUMBERED_STEP_PATTERN = re.compile(
    r"^\s*\d+\.\s+(.+)$"
)

BULLET_PATTERN = re.compile(
    r"^\s*[-*]\s+(.+)$"
)


def clean_markdown_text(
    value: str,
) -> str:
    return (
        value
        .replace("**", "")
        .replace("`", "")
        .strip()
    )


def extract_action_steps(
    content: str,
    maximum_steps: int = 3,
) -> list[str]:
    steps: list[str] = []

    for line in content.splitlines():
        numbered_match = (
            NUMBERED_STEP_PATTERN.match(
                line
            )
        )

        bullet_match = BULLET_PATTERN.match(
            line
        )

        if numbered_match:
            step = numbered_match.group(1)
        elif bullet_match:
            step = bullet_match.group(1)
        else:
            continue

        cleaned_step = clean_markdown_text(
            step
        )

        if (
            cleaned_step
            and cleaned_step not in steps
        ):
            steps.append(cleaned_step)

        if len(steps) >= maximum_steps:
            break

    return steps


def generate_suggested_reply(
    category: str,
    priority: str,
    articles: Sequence[
        KnowledgeArticle
    ],
    missing_information: list[str],
) -> str:
    reply_lines = [
        "Hi, thanks for reaching out.",
        "",
        (
            "This issue appears to be related "
            f"to {category} and has been "
            f"assessed as {priority} priority."
        ),
    ]

    action_steps: list[str] = []

    for article in articles:
        remaining_slots = (
            4 - len(action_steps)
        )

        if remaining_slots <= 0:
            break

        article_steps = extract_action_steps(
            content=article.content,
            maximum_steps=remaining_slots,
        )

        for step in article_steps:
            if step not in action_steps:
                action_steps.append(step)

    if action_steps:
        reply_lines.extend(
            [
                "",
                (
                    "Based on our knowledge "
                    "base, please try the "
                    "following:"
                ),
            ]
        )

        for index, step in enumerate(
            action_steps,
            start=1,
        ):
            reply_lines.append(
                f"{index}. {step}"
            )

    elif articles:
        reply_lines.extend(
            [
                "",
                (
                    "The following knowledge "
                    "base guidance may help:"
                ),
            ]
        )

        for article in articles[:3]:
            reply_lines.append(
                f"- {article.summary}"
            )

    else:
        reply_lines.extend(
            [
                "",
                (
                    "We could not find a "
                    "sufficiently relevant "
                    "knowledge base article."
                ),
            ]
        )

    if missing_information:
        reply_lines.extend(
            [
                "",
                (
                    "To help us investigate "
                    "further, please provide:"
                ),
            ]
        )

        for item in missing_information:
            reply_lines.append(
                f"- {item}"
            )

    if articles:
        reply_lines.extend(
            [
                "",
                "Related knowledge articles:",
            ]
        )

        for article in articles[:3]:
            reply_lines.append(
                f"- {article.title}"
            )

    reply_lines.extend(
        [
            "",
            (
                "Please let us know if the "
                "issue continues after trying "
                "these steps."
            ),
            "",
            "Best regards,",
            "CloudNote Support",
        ]
    )

    return "\n".join(reply_lines)