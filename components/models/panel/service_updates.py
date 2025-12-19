from enum import IntEnum

from pydantic import BaseModel


class ServiceUpdateType(IntEnum):
    NEW_SERVICES = 1
    RATE_DECREASED = 2
    RATE_INCREASED = 3
    SERVICE_ENABLED = 4
    SERVICE_DISABLE = 5


class ServiceUpdate(BaseModel):
    service_id: int
    admin_id: int | None = None
    type: ServiceUpdateType
    previous: str | None = None
    current: str | None = None
    is_active: int = 1
    created_at: int | None
