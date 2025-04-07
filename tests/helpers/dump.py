import subprocess

from config import config


def load_dump(path: str, db: str) -> None:
    subprocess.run(
        f'mysql'
        f' --user={config["db"][0]["user"]}'
        f' --password={config["db"][0]["password"]} {db} '
        f' --host="127.0.0.1" '
        f'< {path}',
        capture_output=True,
        check=True,
        shell=True,
    )


def load_dump_postgresql(path: str, db: str) -> None:
    subprocess.run(
        f'PGPASSWORD={config["db_postgres"][0]["password"]}'
        f' psql'
        f' -U {config["db_postgres"][0]["user"]}'
        f' -h {config["db_postgres"][0]["host"]}'
        f' -p {config["db_postgres"][0]["port"]}'
        f' -d {db} '
        f'< {path}',
        capture_output=True,
        check=True,
        shell=True,
    )
