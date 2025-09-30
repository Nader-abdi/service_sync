from enum import StrEnum

from pydantic import BaseModel

from components.enums import ServiceSyncType

SERVICE_SYNC_GROUP_ID = 'panel-service-updates-consumer'


class KafkaTopics(StrEnum):
    PANEL_SERVICE_UPDATES = 'panel-service-updates'

    # Kafka connector topics.
    # Must be named `{ch_table_name}_sink`
    SYNC_DETAILS_LOG = 'sync_details_log_sink'


class PanelServiceUpdateEvent(BaseModel):
    panel_id: int
    service_id: int
    type: ServiceSyncType = ServiceSyncType.EDIT_SERVICE
