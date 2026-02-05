from datetime import datetime, timezone

from confluent_kafka import Producer

from components.models.kafka import KafkaTopics
from components.models.panel import Service
from components.models.panel.sync_log import PanelLog, SyncDetailsLog, SyncLogReason
from components.models.panels import AdditionalServices, Panel


class SyncLogRepository:
    def __init__(self, producer: Producer) -> None:
        self.producer = producer

    def log_service_update(
            self,
            panel: Panel,
            provider: AdditionalServices,
            provider_service: Service,
            service: Service,
            service_after_update: Service,
            reason: SyncLogReason,
            processing_time: float,
    ) -> None:
        """
        Log service update.
        """
        ch_logs = SyncDetailsLog(
            panel_id=panel.id,
            provider_type=provider.type,
            service_id=service.id,
            panel_settings=PanelLog.model_validate(panel, from_attributes=True).model_dump_json(),
            provider_settings=provider.model_dump_json(),
            service_attributes_before=service.model_dump_json(),
            service_attributes_after=service_after_update.model_dump_json(),
            provider_service_attributes=provider_service.model_dump_json(),
            reason=reason,
            processing_time=processing_time,
            created_at=datetime.now(timezone.utc),
        )
        self.producer.produce(
            topic=KafkaTopics.SYNC_DETAILS_LOG,
            key=str(panel.id).encode('utf-8'),
            value=ch_logs.model_dump_json().encode('utf-8'),
        )
