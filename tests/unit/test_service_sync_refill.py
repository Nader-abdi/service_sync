from decimal import Decimal

import pytest

from components.models.panel.service import Service, ServiceCancelType, ServiceProviderNotify, ServiceRefillType
from components.services.service_sync import ServiceSync


def make_service(
        *,
        auto_refill: int | None = 0,
        refill_type: ServiceRefillType = ServiceRefillType.OFF,
        refill_days: int | None = None,
) -> Service:
    return Service.model_construct(
        id=1,
        price=Decimal("1"),
        provider_id=1,
        provider_rate=Decimal("1"),
        min=1,
        max=1,
        act=1,
        auto_status=1,
        deleted=False,
        increment=1,
        refill_days=refill_days,
        refill_type=refill_type,
        cancel=ServiceCancelType.OFF,
        provider_service_id="1",
        provider_min=1,
        provider_max=1,
        provider_increment=1,
        provider_rate_converted=None,
        provider_notify=ServiceProviderNotify.OFF,
        auto_rate=0,
        auto_rate_fixed=None,
        auto_rate_percent=None,
        auto_min=0,
        auto_max=0,
        auto_cancel=0,
        auto_refill=auto_refill,
        auto_increment=0,
    )


@pytest.mark.parametrize(
    ("panel_auto_refill", "panel_refill_type", "provider_refill_type", "provider_refill_days", "expected"),
    [
        # auto_refill=1: always follow provider
        (1, ServiceRefillType.OFF,         ServiceRefillType.BY_PROVIDER, 30,   {"refill_type": ServiceRefillType.BY_PROVIDER, "refill_days": 30}),
        (1, ServiceRefillType.OFF,         ServiceRefillType.MANUAL,      None, {"refill_type": ServiceRefillType.BY_PROVIDER, "refill_days": None}),
        (1, ServiceRefillType.BY_PROVIDER, ServiceRefillType.OFF,         None, {"refill_type": ServiceRefillType.OFF, "refill_days": None}),
        (1, ServiceRefillType.BY_PROVIDER, ServiceRefillType.BY_PROVIDER, 30,   {"refill_type": ServiceRefillType.BY_PROVIDER, "refill_days": 30}),
        (1, ServiceRefillType.OFF,         ServiceRefillType.OFF,         None, {"refill_type": ServiceRefillType.OFF, "refill_days": None}),
        # auto_refill=1 must NOT override an explicit MANUAL/REFILLER choice, regardless of provider state
        (1, ServiceRefillType.MANUAL,      ServiceRefillType.OFF,         None, {}),
        (1, ServiceRefillType.MANUAL,      ServiceRefillType.BY_PROVIDER, 30,   {}),
        (1, ServiceRefillType.REFILLER,    ServiceRefillType.OFF,         None, {}),
        (1, ServiceRefillType.REFILLER,    ServiceRefillType.BY_PROVIDER, 30,   {}),
        (0,    ServiceRefillType.MANUAL,      ServiceRefillType.BY_PROVIDER, 30,   {}),
        (None, ServiceRefillType.MANUAL,      ServiceRefillType.BY_PROVIDER, 30,   {}),
        (0,    ServiceRefillType.BY_PROVIDER, ServiceRefillType.BY_PROVIDER, 30,   {}),
        (0,    ServiceRefillType.BY_PROVIDER, ServiceRefillType.OFF,         None, {}),
        (0,    ServiceRefillType.MANUAL,      ServiceRefillType.OFF,         None, {}),
        (None, ServiceRefillType.MANUAL,      ServiceRefillType.OFF,         None, {}),
        (0,    ServiceRefillType.REFILLER,    ServiceRefillType.OFF,         None, {}),
    ],
)
def test_resolve_refill_update(
        panel_auto_refill: int | None,
        panel_refill_type: ServiceRefillType,
        provider_refill_type: ServiceRefillType,
        provider_refill_days: int | None,
        expected: dict,
) -> None:
    panel_service = make_service(auto_refill=panel_auto_refill, refill_type=panel_refill_type)
    provider_service = make_service(refill_type=provider_refill_type, refill_days=provider_refill_days)

    assert ServiceSync.resolve_refill_update(panel_service, provider_service) == expected
