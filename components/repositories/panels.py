from cachetools import LRUCache, cachedmethod
from sqlalchemy import Connection, text

from components.models.panels import AdditionalServices, Panel


class PanelsRepository:
    """
    Repository for main database with system info.
    """

    def __init__(self, connection: Connection):
        self.connection = connection

        self.providers_cache: LRUCache = LRUCache(maxsize=10)
        self.panels_cache: LRUCache = LRUCache(maxsize=10)
        self.keys_cache: LRUCache = LRUCache(maxsize=10)

    @cachedmethod(lambda self: self.panels_cache)
    def get_panel(self, panel_id: int) -> Panel:
        query = """
            SELECT * FROM project WHERE id = :panel_id
            """
        result = self.connection.execute(
            text(query),
            {'panel_id': panel_id},
        ).mappings().one()
        return Panel.model_validate(result)

    @cachedmethod(lambda self: self.providers_cache)
    def get_provider(self, provider_id: int) -> AdditionalServices:
        query = """
            SELECT * FROM additional_services WHERE provider_id = :provider_id
            """
        result = self.connection.execute(
            text(query),
            {'provider_id': provider_id},
        ).mappings().one()
        return AdditionalServices.model_validate(result)

    @cachedmethod(lambda self: self.keys_cache)
    def get_panel_users_key(self, panel_id: int) -> dict[int, str]:
        """
        Get keys to providers where panel is registered as user.
        :param panel_id:
        :return: Dictionary with provider_id as key and login_hash as value.
        """

        query = "SELECT login_hash, provider_id FROM user_services where panel_id = :panel_id"
        raw_results = self.connection.execute(text(query), {"panel_id": panel_id}).mappings().all()
        return {raw_result["provider_id"]: raw_result["login_hash"] for raw_result in raw_results}

    def clear_cache(self) -> None:
        self.providers_cache.clear()
        self.panels_cache.clear()
        self.keys_cache.clear()
