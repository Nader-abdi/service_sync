from pydantic import BaseModel


class DBConfig(BaseModel):
    host: str
    port: int
    user: str
    password: str
    database: str | None = None


class DBConfigPostgres(DBConfig):
    port: int = 5432
    database: str = 'panels'


class DBConfigMySQL(DBConfig):
    port: int = 3306
