from sqlalchemy import URL, Engine, create_engine


def get_db_engine(
    username: str,
    password: str,
    host: str,
    port: int,
    database: str | None = None,
) -> Engine:
    return create_engine(
        URL.create(
            drivername='mysql+mysqlconnector',
            username=username,
            password=password,
            host=host,
            port=port,
            database=database,
        ),
        pool_pre_ping=True,
    )
