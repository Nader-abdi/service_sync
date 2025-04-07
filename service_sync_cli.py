import logging
from typing import Annotated

import sentry_sdk
import typer

from components.logs import init_logging

sentry_sdk.init(dsn="https://7c2096b51b47d66dc9cb00829cba7d59@o149500.ingest.us.sentry.io/4507804336259072")

app = typer.Typer()


@app.command()
def services_data_sync_checker(
        insert_sync_tasks: bool = False,
) -> None:
    from components.service_sync_checker import services_data_sync_checker
    from components.system import is_one_instance_running

    logger = logging.getLogger(__name__)

    if not is_one_instance_running('service_sync_cli.py services-data-sync-checker'):
        logger.info('Already running services_data_sync_checker')
        return

    services_data_sync_checker.run(insert_sync_tasks)


@app.command()
def sync_services() -> None:
    from components.workers.service_sync import main

    main()


@app.callback()
def callback(
        loglevel: Annotated[
            str,
            typer.Option(
                help='Log level',
                show_default=True,
                case_sensitive=False,
            ),
        ] = 'INFO',
) -> None:
    init_logging(loglevel)


if __name__ == '__main__':
    app()
