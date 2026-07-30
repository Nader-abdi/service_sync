from typing import Annotated

import sentry_sdk
import typer

from components.logs import init_logging

sentry_sdk.init(dsn="https://7c2096b51b47d66dc9cb00829cba7d59@o149500.ingest.us.sentry.io/4507804336259072")

app = typer.Typer()


@app.command()
def services_data_sync_checker(
        insert_sync_tasks: bool = False,
        max_refill_only_sync_tasks: Annotated[int | None, typer.Option()] = None,
) -> None:
    from components.service_sync_checker import services_data_sync_checker

    services_data_sync_checker.run(
        insert_sync_tasks,
        (
            max_refill_only_sync_tasks
            if max_refill_only_sync_tasks is not None
            else services_data_sync_checker.MAX_REFILL_ONLY_SYNC_TASKS_PER_RUN
        ),
    )


@app.command()
def sync_services() -> None:
    """
    Run kafka consumers to update services when parent service update event occurs.
    """
    from components.workers.service_sync import run_services_sync_workers

    run_services_sync_workers()


@app.command()
def sync_one_service(panel_id: int, service_id: int, full_update: bool = False) -> None:
    """
    Run sync for one specific service.
    """
    from components.workers.service_sync import run_sync_one_service

    run_sync_one_service(panel_id, service_id, full_update)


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
    import ddtrace.auto  # noqa: F401  # import is used to enable ddtrace

    loglevel = 'ERROR'
    init_logging(loglevel)


if __name__ == '__main__':
    app()
