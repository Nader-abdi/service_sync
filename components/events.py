import logging
import signal
import sys
import threading
from typing import Any

GLOBAL_STOP_EVENT = threading.Event()


def handle_signal(*_: Any) -> None:
    logging.info('Received SIGINT/SIGTERM signal')
    if GLOBAL_STOP_EVENT.is_set():
        logging.info('Killing process!')
        sys.exit(1)
    logging.info('Graceful shutdown...')
    GLOBAL_STOP_EVENT.set()


def install_signals() -> None:
    for sig in {signal.SIGINT, signal.SIGTERM}:
        signal.signal(sig, handle_signal)


def ignore_signals() -> None:
    """
    Ignore SIGINT and SIGTERM signals. Use it in child processes.
    """
    for sig in {signal.SIGINT, signal.SIGTERM}:
        signal.signal(sig, signal.SIG_IGN)
