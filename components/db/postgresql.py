from sqlalchemy import URL, Engine, create_engine


def get_postgresql_db_engine(
    username: str,
    password: str,
    host: str,
    port: int,
    database: str | None = None,
    pool_size: int = 0,
    debug_logs: bool = False,
) -> Engine:
    return create_engine(
        URL.create(
            drivername="postgresql+psycopg",
            username=username,
            password=password,
            host=host,
            port=port,
            database=database,
        ),
        pool_pre_ping=True,
        pool_size=pool_size,
        echo=debug_logs,
    )
