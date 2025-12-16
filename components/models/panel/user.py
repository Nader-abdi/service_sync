import decimal

from pydantic import BaseModel, Field


class User(BaseModel):
    id: int
    spent: decimal.Decimal
    discount: int
    allow_hidden_services: int | None = Field(
        default=0,
        description="Flag to allow user see hidden services",
    )
