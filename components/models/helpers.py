import decimal

from pydantic import BaseModel

from components.models.panel import Category
from components.models.panel.service import BaseService


class DependentService(BaseModel):
    panel_service: BaseService
    provider_service: BaseService
    provider_category: Category | None


class DependentServiceChecked(DependentService):
    provider_rate_counted: decimal.Decimal
    additional_data: bytes
    is_refill_only_mismatch: bool = False
