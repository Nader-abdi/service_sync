import functools
import logging
from typing import Any, Callable

import httpx


def get_or_pass(client: httpx.Client, *args: Any, **kwargs: Any) -> None:  # pragma: no cover
    try:
        client.get(*args, **kwargs)
    except (httpx.HTTPError, httpx.StreamError):
        pass
    except Exception as e:
        logging.exception(e)


def site24_cron_monitor(url: str, start: str = 'start', end: str = 'end') -> Callable:  # pragma: no cover
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args: list, **kwargs: dict) -> Any:
            client = httpx.Client()
            if url:
                get_or_pass(client, url=f'{url}/{start}')

            result = func(*args, **kwargs)

            if url:
                get_or_pass(client, url=f'{url}/{end}')
            return result
        return wrapper
    return decorator
