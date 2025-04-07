import decimal

from pydantic import BaseModel


class User(BaseModel):
    id: int
    spent: decimal.Decimal
    discount: int
