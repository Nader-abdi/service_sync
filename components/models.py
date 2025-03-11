import decimal
from enum import IntEnum

from pydantic import BaseModel

MIN_PRICE = decimal.Decimal('0.0001')
RATE_FORMAT = 4


class PanelModulesStatus(IntEnum):
    DISABLED = 0
    ENABLED = 1


class PanelDefaultModules(IntEnum):
    USER_LEVEL_SYSTEM = 10


class ServiceSyncType(IntEnum):
    EDIT_SERVICE = 1
    EDIT_DISCOUNT = 2
    EDIT_CUSTOM_RATE = 3
    CHANGE_LEVEL = 4
    EDIT_LEVEL_SERVICE_DISCOUNT = 5
    SERVICE_SYNC_CHECKER = 6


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


class UserLevel(BaseModel):
    id: int
    total_spent: int
    discount: int


class User(BaseModel):
    id: int
    spent: decimal.Decimal
    discount: int
