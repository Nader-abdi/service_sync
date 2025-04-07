from pydantic import BaseModel

from components.enums import ServiceSyncType


class PanelServiceUpdateEvent(BaseModel):
    panel_id: int
    service_id: int
    type: ServiceSyncType = ServiceSyncType.EDIT_SERVICE
