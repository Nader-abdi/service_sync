from enum import StrEnum

from pydantic import BaseModel

from components.enums import ServiceSyncType

SERVICE_SYNC_GROUP_ID = 'panel-service-updates-consumer'


class KafkaTopics(StrEnum):
    PANEL_SERVICE_UPDATES = 'panel-service-updates'
    SYNC_DETAILS_LOG = 'sync_details_log'  # MUST be same as ClickHouse table name


class PanelServiceUpdateEvent(BaseModel):
    panel_id: int
    service_id: int
    type: ServiceSyncType = ServiceSyncType.EDIT_SERVICE
