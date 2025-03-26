from pp_python_libs.crypto import get_decrypted_key
from sqlalchemy import Connection, text

from components.models import User
from config import CRYPTO_CONFIG


def get_user_by_apikey_encoded(
        apikey_encoded: str,
        panel_db: str,
        connection: Connection,
) -> User | None:
    apikey = get_decrypted_key(
        apikey_encoded.encode(),
        CRYPTO_CONFIG,
    )
    query = f"""
    SELECT id, spent, discount FROM `{panel_db}`.`users`
    WHERE `users`.apikey_hash = :apikey and `users`.apikey_hash is not null and `users`.apikey_hash <> ""
    """
    result = connection.execute(text(query), {'apikey': apikey}).mappings().one_or_none()
    return User(
        id=result['id'],
        spent=result['spent'],
        discount=result['discount'],
    ) if result else None
