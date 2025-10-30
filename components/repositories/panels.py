from functools import partial

from cachetools import Cache, cachedmethod
from cachetools.keys import methodkey
from sqlalchemy import Connection, text

from components.models.panels import AdditionalServices, Panel, ProjectStatus


class PanelsRepository:
    """
    Repository for main database with system info.
    """

    def __init__(
            self,
            connection: Connection,
            cache: Cache,
    ):
        self.connection = connection
        self.cache = cache

    @cachedmethod(lambda self: self.cache, key=partial(methodkey, method='get_panels'))
    def get_panel(self, panel_id: int) -> Panel:
        query = """
            SELECT * FROM project WHERE id = :panel_id
            """
        result = self.connection.execute(
            text(query),
            {'panel_id': panel_id},
        ).mappings().one()
        return Panel.model_validate(result)

    @staticmethod
    def is_panel_active(panel: Panel) -> bool:
        return panel.db != "" and (panel.act not in (ProjectStatus.ARCHIVED, ProjectStatus.REMOVED, ProjectStatus.TERMINATED))

    @cachedmethod(lambda self: self.cache, key=partial(methodkey, method='get_provider'))
    def get_provider(self, provider_id: int) -> AdditionalServices:
        query = """
            SELECT * FROM additional_services WHERE provider_id = :provider_id
            """
        result = self.connection.execute(
            text(query),
            {'provider_id': provider_id},
        ).mappings().one()
        return AdditionalServices.model_validate(result)

    @cachedmethod(lambda self: self.cache, key=partial(methodkey, 'get_panel_users_key'))
    def get_panel_users_key(self, panel_id: int) -> dict[int, str]:
        """
        Get keys to providers where panel is registered as user.
        :param panel_id:
        :return: Dictionary with provider_id as key and login_hash as value.
        """

        query = "SELECT login_hash, provider_id FROM user_services where panel_id = :panel_id"
        raw_results = self.connection.execute(text(query), {"panel_id": panel_id}).mappings().all()
        return {raw_result["provider_id"]: raw_result["login_hash"] for raw_result in raw_results}
