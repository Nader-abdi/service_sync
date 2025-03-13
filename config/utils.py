import json
import os
from typing import Any

import sentry_sdk


def get_config() -> dict[str, Any]:
    base_path = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))

    config_path = '/var/www/cfg/config.json'
    default_config_path = base_path + '/config/config-example.json'
    local_config_path = base_path + '/config/config-local.json'

    if os.path.exists(local_config_path):
        config_path = local_config_path  # pragma: no cover
    elif not os.path.exists(config_path):
        config_path = default_config_path

    with open(config_path, 'r', encoding="utf-8") as config_file:
        config = json.load(config_file)
    if 'sentry_key' in config['service_sync_v2']:
        sentry_sdk.init(dsn=config['service_sync_v2']['sentry_key'])
    return config
