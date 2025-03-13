import subprocess

from config import config


def load_dump(path: str, db: str):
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
