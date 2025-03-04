import decimal
from enum import IntEnum

from pydantic import BaseModel


class UserPriceMode(IntEnum):
    VALUE = 0
    PERCENT = 1


class CustomRate(BaseModel):
    price: decimal.Decimal
    percent: UserPriceMode
