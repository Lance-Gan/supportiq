import re
from dataclasses import dataclass


@dataclass(frozen=True)
class MissingInformationResult:
    items: list[str]
    completeness_score: float


EMAIL_PATTERN = re.compile(
    r"\b[A-Za-z0-9._%+-]+"
    r"@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
)


CATEGORY_REQUIREMENTS: dict[
    str,
    tuple[
        tuple[str, tuple[str, ...]],
        ...,
    ],
] = {
    "Billing": (
        (
            "The invoice or transaction reference",
            (
                "invoice number",
                "invoice #",
                "transaction id",
                "transaction reference",
                "receipt number",
            ),
        ),
        (
            "The transaction date",
            (
                "transaction date",
                "charged on",
                "payment date",
                "billing date",
            ),
        ),
        (
            "The charged amount",
            (
                "$",
                "aud",
                "usd",
                "amount",
                "dollars",
            ),
        ),
        (
            "The payment method or last four card digits",
            (
                "credit card",
                "debit card",
                "paypal",
                "last four",
                "ending in",
                "payment method",
            ),
        ),
    ),
    "Account": (
        (
            "The email address associated with the account",
            (
                "@",
                "account email",
                "email address",
            ),
        ),
        (
            "The exact error message",
            (
                "error message",
                "error says",
                "message says",
                "error code",
            ),
        ),
        (
            "When the issue occurred",
            (
                "today",
                "yesterday",
                "this morning",
                "this afternoon",
                "at ",
                "on ",
            ),
        ),
    ),
    "Bug Report": (
        (
            "The device and operating system",
            (
                "macos",
                "windows",
                "ios",
                "android",
                "iphone",
                "ipad",
                "macbook",
                "device",
            ),
        ),
        (
            "The application version",
            (
                "app version",
                "version ",
                "build ",
            ),
        ),
        (
            "The exact error message",
            (
                "error message",
                "error code",
                "stack trace",
                "message says",
            ),
        ),
        (
            "Steps that reproduce the problem",
            (
                "steps to reproduce",
                "every time",
                "after i",
                "when i",
                "whenever",
            ),
        ),
    ),
    "Security": (
        (
            "The affected account email",
            (
                "@",
                "account email",
                "email address",
            ),
        ),
        (
            "The time of the suspicious activity",
            (
                "today",
                "yesterday",
                "login time",
                "at ",
                "on ",
            ),
        ),
        (
            "Whether the password has already been changed",
            (
                "changed my password",
                "reset my password",
                "new password",
            ),
        ),
        (
            "Details of the suspicious login or access",
            (
                "ip address",
                "location",
                "device",
                "browser",
                "login activity",
            ),
        ),
    ),
    "Subscription": (
        (
            "The current subscription plan",
            (
                "basic",
                "pro",
                "business",
                "enterprise",
                "current plan",
            ),
        ),
        (
            "The requested subscription change",
            (
                "cancel",
                "upgrade",
                "downgrade",
                "renew",
            ),
        ),
        (
            "The next billing or renewal date",
            (
                "billing date",
                "renewal date",
                "renews on",
                "next charge",
            ),
        ),
    ),
    "Technical Issue": (
        (
            "The device, browser or application version",
            (
                "chrome",
                "safari",
                "firefox",
                "edge",
                "macos",
                "windows",
                "ios",
                "android",
                "version ",
            ),
        ),
        (
            "The exact error message",
            (
                "error message",
                "error code",
                "message says",
            ),
        ),
        (
            "Steps that reproduce the issue",
            (
                "when i",
                "after i",
                "every time",
                "steps to reproduce",
            ),
        ),
    ),
    "Feature Request": (
        (
            "The user problem or use case",
            (
                "use case",
                "we need",
                "i need",
                "our team",
                "because",
            ),
        ),
        (
            "The expected behaviour",
            (
                "should",
                "would like",
                "expected",
                "please add",
            ),
        ),
        (
            "The expected user or business impact",
            (
                "save time",
                "business impact",
                "users",
                "customers",
                "team",
            ),
        ),
    ),
}


GENERAL_REQUIREMENTS = (
    (
        "What the user expected to happen",
        (
            "expected",
            "should",
            "wanted",
            "trying to",
        ),
    ),
    (
        "What actually happened",
        (
            "instead",
            "but",
            "actual",
            "happened",
            "received",
        ),
    ),
    (
        "Any error message or screenshot details",
        (
            "error",
            "screenshot",
            "message",
            "code",
        ),
    ),
)


def contains_any(
    text: str,
    signals: tuple[str, ...],
) -> bool:
    return any(
        signal in text
        for signal in signals
    )


def detect_missing_information(
    title: str,
    description: str,
    category: str,
) -> MissingInformationResult:
    text = (
        f"{title}\n{description}"
    ).lower()

    requirements = CATEGORY_REQUIREMENTS.get(
        category,
        GENERAL_REQUIREMENTS,
    )

    missing_items: list[str] = []

    for label, signals in requirements:
        present = contains_any(
            text=text,
            signals=signals,
        )

        if (
            "email" in label.lower()
            and EMAIL_PATTERN.search(text)
        ):
            present = True

        if not present:
            missing_items.append(label)

    total_requirements = len(requirements)

    completed_requirements = (
        total_requirements
        - len(missing_items)
    )

    completeness_score = round(
        completed_requirements
        / total_requirements,
        2,
    )

    return MissingInformationResult(
        items=missing_items,
        completeness_score=(
            completeness_score
        ),
    )