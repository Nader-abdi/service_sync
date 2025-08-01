import logging
from threading import Thread
from typing import Callable
from pydantic import BaseModel
from modules.signal_handler import GLOBAL_STOP_EVENT


class ThreadsObserver:
    def __init__(self, threads: dict[str, list[Thread]]) -> None:
        self.threads = threads
        self.daemon = None
        self.watchdog_notification_type = None
        self.journal = None
        try:
            from cysystemd import daemon, journal
            self.daemon = daemon
            self.journal = journal
            self.watchdog_notification_type = daemon.Notification.WATCHDOG
            logging.info("Systemd integration enabled")
        except ModuleNotFoundError:
            logging.debug('No module to communicate with systemd on this platform, observer stops...')

    def run(self) -> None:
        while not GLOBAL_STOP_EVENT.is_set():
            self._observe()
            GLOBAL_STOP_EVENT.wait(1)

    def _observe(self) -> None:
        groups_state = []
        for group_name, group_threads in self.threads.items():
            group_state = all([thread.is_alive() for thread in group_threads])
            groups_state.append(group_state)

            if not group_state and self.journal:
                self.journal.write(f'Thread or threads from {group_name} is dead')

        if self.daemon and (all(groups_state) or GLOBAL_STOP_EVENT.is_set()):
            self.daemon.notify(self.watchdog_notification_type)
