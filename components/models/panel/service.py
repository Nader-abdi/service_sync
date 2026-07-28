import decimal
from enum import IntEnum

from pydantic import BaseModel, Field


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
    auto_status: int
    deleted: bool

    hidden_for_users: int | None = Field(
        default=0,
        description="Flag if service is hidden from users without allow_hidden_services permission",
    )
    cancel: ServiceCancelType = ServiceCancelType.OFF
    auto_cancel: int | None = None
    refill_type: ServiceRefillType = ServiceRefillType.OFF
    refill_days: int | None = None
    auto_refill: int | None = None


class Service(BaseService):
    cid: int | None = None
    increment: int
    refill_days: int | None
    refill_type: ServiceRefillType
    cancel: ServiceCancelType

    provider_service_id: str | None
    provider_min: int | None
    provider_max: int | None
    provider_increment: int | None
    provider_rate_converted: decimal.Decimal | None
    provider_notify: ServiceProviderNotify

    auto_rate: int | None
    auto_rate_fixed: decimal.Decimal | None
    auto_rate_percent: int | None
    auto_min: int | None
    auto_max: int | None
    auto_cancel: int | None
    auto_refill: int | None
    auto_increment: int | None
