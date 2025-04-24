import logging
import threading
from contextlib import closing

import sqlalchemy.exc
from cachetools import Cache, TTLCache
from confluent_kafka import Consumer, Message
from sqlalchemy import Engine

from components.db.mysql import get_db_engine
from components.db.postgresql import get_postgresql_db_engine
from components.events import GLOBAL_STOP_EVENT, install_signals
from components.models.message_schema import PanelServiceUpdateEvent
from components.repositories.panels import PanelsRepository
from components.repositories.service_relations import PanelServicesRelationsRepository
from components.repositories.services import ServicesRepository
from components.repositories.sync_logs import SyncLogRepository
from components.repositories.users import UsersRepository
from components.services.converter import RateConverter
from components.services.service_sync import ServiceSync
from config import config

SERVICE_SYNC_TOPIC = 'panel-service-updates'
SERVICE_SYNC_GROUP_ID = 'panel-service-updates-consumer'
WORKERS = 1


def process_panel_service_update_event(
        event: PanelServiceUpdateEvent,
        mysql_engine: Engine,
        postgresql_engine: Engine,
        rates_cache: Cache,
) -> None:
    """
    Process the message received from Kafka.
    """
    with (
        mysql_engine.connect() as connection,
        postgresql_engine.connect() as pg_connection,
    ):
        tree_service = PanelServicesRelationsRepository(pg_connection)
        panels_repo = PanelsRepository(connection)
        services_repo = ServicesRepository(connection)
        users_repo = UsersRepository(connection)
        converter = RateConverter(connection, cache=rates_cache)
        sync_logs_repo = SyncLogRepository(connection)
        sync_service = ServiceSync(
            tree_service,
            panels_repo,
            services_repo,
            users_repo,
            sync_logs_repo,
            converter,
        )
        with connection.begin():
            sync_service.update_services_in_tree(
                event.panel_id,
                event.service_id,
            )


def worker(
    mysql_engine: Engine,
    postgresql_engine: Engine,
    rates_cache: Cache,
) -> None:
    consumer = Consumer(
        {
            "bootstrap.servers": ','.join(config["kafka"]["bootstrap_servers"]),
            "group.id": SERVICE_SYNC_GROUP_ID,
            "auto.offset.reset": "earliest",
            "isolation.level": "read_uncommitted",
            "enable.auto.commit": False,
        }
    )
    consumer.subscribe([SERVICE_SYNC_TOPIC])

    with closing(consumer) as consumer:
        while not GLOBAL_STOP_EVENT.is_set():
            message: Message | None = consumer.poll(1)

            if message is None:
                continue

            if message.error():
                logging.error(message.error())
                GLOBAL_STOP_EVENT.wait(1)
                continue

            try:
                logging.info('received message with offset: %s', message.offset())
                event = PanelServiceUpdateEvent.model_validate_json(message.value())
                process_panel_service_update_event(
                    event,
                    mysql_engine=mysql_engine,
                    postgresql_engine=postgresql_engine,
                    rates_cache=rates_cache,
                )
                consumer.commit()
            except sqlalchemy.exc.OperationalError as e:
                # rollback to the last committed offset
                logging.exception(e)
                topic_partitions = consumer.assignment()
                committed_offsets = consumer.committed(topic_partitions)
                for tp in committed_offsets:
                    logging.info(f"Topic: {tp.topic}, Partition: {tp.partition}, Offset: {tp.offset}")
                    consumer.seek(tp)
                continue
            except Exception as e:
                # log the exception and commit the message to avoid infinite loop
                logging.exception(e)
                consumer.commit()


def run_services_sync_workers() -> None:
    install_signals()

    mysql_engine = get_db_engine(
        host=config['db'][0]['host'],
        port=config['db'][0]['port'],
        username=config['db'][0]['user'],
        password=config['db'][0]['password'],
        database=config['db'][0]['database'],
        pool_size=WORKERS,
    )
    postgresql_engine = get_postgresql_db_engine(
        host=config['db_postgres'][0]['host'],
        port=config['db_postgres'][0]['port'],
        username=config['db_postgres'][0]['user'],
        password=config['db_postgres'][0]['password'],
        database=config['db_postgres'][0]['database'],
        pool_size=WORKERS,
    )
    rates_cache: Cache = TTLCache(maxsize=1, ttl=60)

    logging.info('Starting %s workers', WORKERS)
    threads = []
    for _ in range(WORKERS):
        thread = threading.Thread(
            target=worker,
            kwargs={
                'mysql_engine': mysql_engine,
                'postgresql_engine': postgresql_engine,
                'rates_cache': rates_cache,
            },
        )
        thread.start()
        threads.append(thread)

    for thread in threads:
        thread.join()

    logging.info('All done threads finished.')


def run_sync_one_service(panel_id: int, service_id: int) -> None:
    mysql_engine = get_db_engine(
        host=config['db'][0]['host'],
        port=config['db'][0]['port'],
        username=config['db'][0]['user'],
        password=config['db'][0]['password'],
        database=config['db'][0]['database'],
        pool_size=1,
    )
    postgresql_engine = get_postgresql_db_engine(
        host=config['db_postgres'][0]['host'],
        port=config['db_postgres'][0]['port'],
        username=config['db_postgres'][0]['user'],
        password=config['db_postgres'][0]['password'],
        database=config['db_postgres'][0]['database'],
        pool_size=1,
    )
    rates_cache: Cache = TTLCache(maxsize=1, ttl=60)
    event = PanelServiceUpdateEvent(
        panel_id=panel_id,
        service_id=service_id,
    )
    process_panel_service_update_event(
        event,
        mysql_engine=mysql_engine,
        postgresql_engine=postgresql_engine,
        rates_cache=rates_cache,
    )
