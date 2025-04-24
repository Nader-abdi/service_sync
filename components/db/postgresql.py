from sqlalchemy import URL, Engine, create_engine

from config.models import DBConfigPostgres


def get_postgresql_db_engine(
    db_config: DBConfigPostgres,
    pool_size: int = 0,
    debug_logs: bool = False,
) -> Engine:
    return create_engine(
        URL.create(
            drivername="postgresql+psycopg",
            username=db_config.user,
            password=db_config.password,
            host=db_config.host,
            port=db_config.port,
            database=db_config.database,
        ),
        pool_pre_ping=True,
        pool_size=pool_size,
        echo=debug_logs,
    )
