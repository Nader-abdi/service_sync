from pp_python_libs.crypto import get_decrypted_key
from sqlalchemy import Connection, text

from components.models.panel import User
from components.repositories.discounts import UserDiscountRepository
from config import CRYPTO_CONFIG


class UsersRepository:
    def __init__(self, connection: Connection) -> None:
        self.connection = connection

    def get_user_by_apikey_encoded(
            self,
            apikey_encoded: str | None,
            panel_db: str,
    ) -> User | None:
        if not apikey_encoded:
            return None
        apikey = get_decrypted_key(
            apikey_encoded.encode(),
            CRYPTO_CONFIG,
        )
        query = f"""
        SELECT id, spent, discount FROM `{panel_db}`.`users`
        WHERE `users`.apikey_hash = :apikey and `users`.apikey_hash is not null and `users`.apikey_hash <> ""
        """
        result = self.connection.execute(text(query), {'apikey': apikey}).mappings().one_or_none()
        return User(
            id=result['id'],
            spent=result['spent'],
            discount=result['discount'],
        ) if result else None

    def get_user_discount_repo(self, panel_id: int, panel_db: str, user: User) -> UserDiscountRepository:
        return UserDiscountRepository(panel_id, panel_db, user, self.connection)
