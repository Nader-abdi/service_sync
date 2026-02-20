from datetime import datetime
from decimal import Decimal
from enum import IntEnum

from pydantic import BaseModel, ConfigDict, Field, field_serializer

from components.models.panels import Panel


class SyncLogReason(IntEnum):
    FORM_CHANGE_PROVIDER = 1
    FORM_SAVE_SERVICE = 2
    CRON_SYNC_SERVICES = 3
    FORM_MASS_EDIT_RATES = 4
    FORM_MASS_CONVERT_RATE = 5
    FORM_DUPLICATE_SERVICE = 7
    SYNC_API_PYTHON = 6
    FORM_IMPORT_SERVICE = 8
    FORM_CREATE_SERVICE = 9
    FORM_RESTORE_SERVICE = 10
    PYTHON_SYNC_SERVICES = 11


class SyncLogToInsert(BaseModel):
    provider_type: int
    service_id: int
    sync_id: int | None

    old_min: int | None
    old_max: int | None
    old_increment: int | None
    old_rate: Decimal | None
    old_status: int | None
    old_cancel: int | None
    old_refill_days: int | None

    provider_currency: str
    provider_min: int | None
    provider_max: int | None
    provider_increment: int | None
    provider_rate: Decimal | None
    provider_rate_converted: Decimal | None
    provider_status: int | None

    new_rate: Decimal | None
    reason: SyncLogReason | None
    created_at: int


class SyncDetailsLog(BaseModel):
    panel_id: int
    provider_type: int
    service_id: int

    panel_settings: str
    provider_settings: str
    service_attributes_before: str
    service_attributes_after: str
    provider_service_attributes: str

    reason: SyncLogReason
    created_at: datetime
    processing_time: float

    @field_serializer("created_at")
    def created_at_utc_str(self, value: datetime) -> str:
        return value.strftime("%Y-%m-%d %H:%M:%S")


class PanelLog(Panel):
    """
    Panel model for logging with aliased fields. Attributes in logs have names different from the database field names.
    """
    id: int = Field(alias="panel_id")
    currency_code: str = Field(alias="currency")

    model_config = ConfigDict(
        validate_by_name=True,
        serialize_by_alias=True,
    )
