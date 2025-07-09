import decimal

from pydantic import BaseModel

from components.models.panel.service import BaseService


class DependentService(BaseModel):
    panel_service: BaseService
    provider_service: BaseService


class DependentServiceChecked(DependentService):
    provider_rate_counted: decimal.Decimal
    additional_data: bytes
