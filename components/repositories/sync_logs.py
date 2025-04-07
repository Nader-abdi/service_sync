import time

from sqlalchemy import Connection, text

from components.models.panel import Service
from components.models.panel.sync_log import SyncLogReason, SyncLogToInsert
from components.models.panels import AdditionalServices, Panel


class SyncLogRepository:
    def __init__(self, connection: Connection):
        self.connection = connection

    def log_service_update(
            self,
            panel: Panel,
            provider: AdditionalServices,
            provider_service: Service,
            service: Service,
            service_after_update: Service,
            reason: SyncLogReason,
    ) -> None:
        """
        Log service update.
        """
        logs = SyncLogToInsert(
            provider_type=provider.type,
            service_id=service.id,
            sync_id=None,  # todo

            old_min=service.min,
            old_max=service.max,
            old_increment=service.increment,
            old_rate=service.price,
            old_status=service.act,
            old_cancel=service.cancel,
            old_refill_days=service.refill_days,

            provider_currency=provider.currency,
            provider_min=service_after_update.provider_min,
            provider_max=service_after_update.provider_max,
            provider_increment=service_after_update.provider_increment,
            provider_rate=service_after_update.provider_rate,
            provider_rate_converted=service_after_update.provider_rate_converted,
            provider_status=provider_service.act,

            new_rate=service_after_update.price,
            reason=reason,
            created_at=int(time.time()),
        )
        params = logs.model_dump()
        self.connection.execute(
            text(
                f"""
                INSERT INTO `{panel.db}`.`sync_log` ({", ".join(params.keys())})
                VALUES ({", ".join(f":{key}" for key in params.keys())});
                """
            ),
            params,
        )
