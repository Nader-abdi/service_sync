from typing import Any

LOGGING_CONFIG: dict[str, Any] = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'standard': {
            'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'standard',
            'level': 'INFO',
        },
    },
    'loggers': {
        '': {
            'handlers': ['console'],
            'level': 'DEBUG',
        },
    },
}


def init_logging(loglevel: str) -> None:
    import logging.config
    LOGGING_CONFIG['loggers']['']['level'] = loglevel
    LOGGING_CONFIG['handlers']['console']['level'] = loglevel

    logging.config.dictConfig(LOGGING_CONFIG)
