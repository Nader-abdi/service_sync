import decimal
from enum import IntEnum

from pydantic import BaseModel


class UserPriceMode(IntEnum):
    VALUE = 0
    PERCENT = 1


class CustomRate(BaseModel):
    price: decimal.Decimal
    percent: UserPriceMode


class InternalProviderInfo(BaseModel):
    provider_id: int
    panel_id: int
    db: str


class Panel(BaseModel):
    id: int
    db: str
    site: str
    service_auto_rate_format: int


class Service(BaseModel):
    id: int
    price: decimal.Decimal
    provider_id: int | None
    provider_rate: decimal.Decimal | None
    min: int
    max: int
    act: int


class DependentService(BaseModel):
    panel_service: Service
    provider_service: Service


class DependentServiceChecked(DependentService):
    provider_rate_counted: decimal.Decimal
