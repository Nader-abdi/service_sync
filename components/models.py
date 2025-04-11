import decimal

from pydantic import BaseModel

from components.enums import UserPriceMode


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
    provider_id: int | None = None
    provider_rate: decimal.Decimal | None = None
    min: int = 1
    max: int = 1000
    act: int = 1


class DependentService(BaseModel):
    panel_service: Service
    provider_service: Service


class DependentServiceChecked(DependentService):
    provider_rate_counted: decimal.Decimal
    custom_rate: CustomRate
    user_discount: int
    user_level_discount: int


class UserLevel(BaseModel):
    id: int
    total_spent: int
    discount: int


class User(BaseModel):
    id: int
    spent: decimal.Decimal
    discount: int
