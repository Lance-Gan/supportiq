from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


TicketStatus = Literal[
    "open",
    "in_progress",
    "resolved",
    "closed",
]


class TicketCreate(BaseModel):
    title: str = Field(
        min_length=3,
        max_length=200,
        examples=["Charged twice for subscription"],
    )

    description: str = Field(
        min_length=10,
        max_length=5000,
        examples=[
            "I upgraded to the Pro plan but was charged twice."
        ],
    )


class TicketStatusUpdate(BaseModel):
    status: TicketStatus


class TicketResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    category: str | None
    priority: str | None
    status: str
    created_at: datetime
    updated_at: datetime