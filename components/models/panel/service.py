import decimal
from enum import IntEnum

from pydantic import BaseModel


class ServiceCancelType(IntEnum):
    OFF = 0
    ON = 1


class ServiceProviderNotify(IntEnum):
    OFF = 0
    ON = 1


class ServiceRefillType(IntEnum):
    OFF = 0
    BY_PROVIDER = 1
    REFILLER = 2
    MANUAL = 3


class BaseService(BaseModel):
    id: int
    price: decimal.Decimal
    provider_id: int | None
    provider_rate: decimal.Decimal | None
    min: int
    max: int
    act: int


class Service(BaseService):
    cid: int | None = None
    increment: int
    refill_days: int | None
    refill_type: ServiceRefillType
    cancel: ServiceCancelType
    deleted: bool

    provider_id: int | None
    provider_service_id: str | None
    provider_min: int | None
    provider_max: int | None
    provider_increment: int | None
    provider_rate_converted: decimal.Decimal | None
    provider_notify: ServiceProviderNotify

    auto_rate: int | None
    auto_rate_fixed: decimal.Decimal | None
    auto_rate_percent: int | None
    auto_status: int | None
    auto_min: int | None
    auto_max: int | None
    auto_increment: int | None
