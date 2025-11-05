import logging
import threading
from contextlib import closing

import sqlalchemy.exc
from cachetools import Cache, LRUCache, TTLCache
from confluent_kafka import Consumer, Message, Producer
from sqlalchemy import Engine

from components.db.mysql import get_db_engine
from components.db.postgresql import get_postgresql_db_engine
from components.events import GLOBAL_STOP_EVENT, install_signals
from components.models.kafka import SERVICE_SYNC_GROUP_ID, KafkaTopics, PanelServiceUpdateEvent
from components.repositories.panels import PanelsRepository
from components.repositories.service_relations import PanelServicesRelationsRepository
from components.repositories.services import ServicesRepository
from components.repositories.sync_logs import SyncLogRepository
from components.repositories.users import UsersRepository
from components.services.converter import RateConverter
from components.services.service_sync import ServiceSync
from components.watchdog import ThreadsObserver
from config import config
from config.models import DBConfigMySQL, DBConfigPostgres

WORKERS = 10


def process_panel_service_update_event(
        event: PanelServiceUpdateEvent,
        mysql_engine: Engine,
        postgresql_engine: Engine,
        kafka_producer: Producer,
        rates_cache: Cache,
        panels_cache: Cache,
        full_update: bool = False,
) -> None:
    """
    Process the message received from Kafka.

    full_update – if True, do not skip services that are not changed. Fully check entire tree.
    """
    with (
        mysql_engine.connect() as connection,
        postgresql_engine.connect() as pg_connection,
    ):
        tree_service = PanelServicesRelationsRepository(pg_connection)
        panels_repo = PanelsRepository(connection, panels_cache)
        services_repo = ServicesRepository(connection)
        users_repo = UsersRepository(connection)
        converter = RateConverter(connection, cache=rates_cache)
        sync_logs_repo = SyncLogRepository(kafka_producer)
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
                full_update=full_update,
            )


def worker(
    mysql_engine: Engine,
    postgresql_engine: Engine,
    kafka_producer: Producer,
    rates_cache: Cache,
) -> None:
    consumer = Consumer(
        {
            "bootstrap.servers": ','.join(config["kafka"]["brokers"]),
            "group.id": SERVICE_SYNC_GROUP_ID,
            "auto.offset.reset": "earliest",
            "isolation.level": "read_uncommitted",
            "enable.auto.commit": False,
        }
    )
    consumer.subscribe([KafkaTopics.PANEL_SERVICE_UPDATES])

    with closing(consumer) as consumer:
        while not GLOBAL_STOP_EVENT.is_set():
            message: Message | None = consumer.poll(1)

            if message is None:
                continue

            if message.error():
                logging.error(message.error())
                GLOBAL_STOP_EVENT.wait(1)
                continue

            panels_cache: Cache = LRUCache(maxsize=100)
            try:
                logging.info('received message with offset: %s', message.offset())
                event = PanelServiceUpdateEvent.model_validate_json(message.value())
                process_panel_service_update_event(
                    event,
                    mysql_engine=mysql_engine,
                    postgresql_engine=postgresql_engine,
                    kafka_producer=kafka_producer,
                    rates_cache=rates_cache,
                    panels_cache=panels_cache,
                )
                consumer.commit()
                kafka_producer.flush()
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
            finally:
                panels_cache.clear()


def run_services_sync_workers() -> None:
    install_signals()

    mysql_config = DBConfigMySQL.model_validate(config['db'][0])
    mysql_engine = get_db_engine(mysql_config, pool_size=WORKERS)
    pg_config = DBConfigPostgres.model_validate(config['db_postgres'][0])
    postgresql_engine = get_postgresql_db_engine(pg_config, pool_size=WORKERS)
    kafka_producer = Producer(
        {
            "bootstrap.servers": ','.join(config["kafka"]["brokers"]),
        }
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
                'kafka_producer': kafka_producer,
                'rates_cache': rates_cache,
            },
        )
        thread.start()
        threads.append(thread)

    observer = ThreadsObserver(threads)
    observer_thread = threading.Thread(target=observer.run, daemon=True)
    observer_thread.start()

    for thread in threads:
        thread.join()
    kafka_producer.flush()

    logging.info('All done threads finished.')


def run_sync_one_service(
        panel_id: int,
        service_id: int,
        full_update: bool = False,
) -> None:
    mysql_engine = get_db_engine(DBConfigMySQL.model_validate(config['db'][0]))
    postgresql_engine = get_postgresql_db_engine(DBConfigPostgres.model_validate(config['db_postgres'][0]))
    kafka_producer = Producer(
        {
            "bootstrap.servers": ','.join(config["kafka"]["brokers"]),
        }
    )
    rates_cache: Cache = TTLCache(maxsize=1, ttl=60)
    panels_cache: Cache = LRUCache(maxsize=100)
    event = PanelServiceUpdateEvent(
        panel_id=panel_id,
        service_id=service_id,
    )
    process_panel_service_update_event(
        event,
        mysql_engine=mysql_engine,
        postgresql_engine=postgresql_engine,
        kafka_producer=kafka_producer,
        rates_cache=rates_cache,
        panels_cache=panels_cache,
        full_update=full_update,
    )
    kafka_producer.flush()
