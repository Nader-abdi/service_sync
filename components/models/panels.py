import decimal
from enum import IntEnum

from pydantic import BaseModel, ConfigDict


class ProjectStatus(IntEnum):
    FROZEN = 0
    ACTIVE = 1
    TERMINATED = 2
    PENDING = 3
    CANCELED = 4
    ARCHIVED = 5
    REMOVED = 6
    SUSPENDED = 7


class InternalProviderInfo(BaseModel):
    provider_id: int
    panel_id: int
    db: str
    service_auto_status: int | None = 0


class Panel(BaseModel):
    id: int
    db: str
    act: ProjectStatus
    site: str
    service_auto_rate_format: int
    currency_code: str


class ProviderType(IntEnum):
    EXTERNAL = 0
    PERFECT_PANEL = 1


class AdditionalServices(BaseModel):
    provider_id: int
    panel_id: int
    service_auto_rate: int | None = 0
    service_auto_status: int | None = 0
    currency: str
    type: ProviderType


class PanelServicesRelation(BaseModel):
    id: int
    panel_id: int
    service_id: int
    parent_panel_id: int | None
    parent_service_id: int | None
    parent_provider_id: int | None
    parent_provider_type: ProviderType | None


class PanelServicesRelationDepth(PanelServicesRelation):
    depth: int

    model_config = ConfigDict(frozen=True)


class ExchangeRate(BaseModel):
    id: int
    source_currency: str
    currency: str
    rate: decimal.Decimal
    created_at: int
