from enum import StrEnum

from pydantic import BaseModel, Field

from components.enums import ServiceSyncType

SERVICE_SYNC_GROUP_ID = 'panel-service-updates-consumer'


class KafkaTopics(StrEnum):
    PANEL_SERVICE_UPDATES = 'panel-service-updates'

    # Kafka connector topics.
    # Must be named `{ch_table_name}_sink`
    SYNC_DETAILS_LOG = 'sync_details_log_sink'


class PanelServiceUpdateEvent(BaseModel):
    panel_id: int
    provider_id: int | None = Field(
        default=None,
        description="provider_id of panel with panel_id which initiated sync. Corresponds to panel_id",
    )
    service_id: int = Field(
        default=0,
        description="Use non-zero service_id to sync specific service. When 0, all services used by user_id are synced.",
    )
    user_id: int | None = Field(
        default=None,
        description="Use non-zero value to sync all services used by user_id. When 0, specific service_id must be specified.",
    )
    task_created_at: int | None = Field(
        default=0,
        description="Timestamp when event was places to kafka topic",
    )
    type: ServiceSyncType | int = ServiceSyncType.EDIT_SERVICE
