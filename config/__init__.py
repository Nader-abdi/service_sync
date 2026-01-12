import decimal

from pp_python_libs.crypto import CryptoConfig
from pydantic import SecretBytes

from config.utils import get_config

config = get_config()

MIN_PRICE = decimal.Decimal('0.0001')
RATE_FORMAT = 4
CRYPTO_CONFIG = CryptoConfig(
    master_key=SecretBytes(config['master_key'].encode()),
    key_size=config['key_size'],
    block_size=config['block_size'],
)

DD_SERVICE = 'service-sync-internal'
