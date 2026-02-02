from functools import partial

from cachetools import Cache, cachedmethod
from cachetools.keys import methodkey
from sqlalchemy import Connection, text

from components.enums import PanelDefaultModules, PanelModulesStatus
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
    def get_panel_users_key(self, panel_id: int, provider_id: int) -> dict[int, str]:
        """
        Get keys to providers where panel is registered as user.
        :param panel_id:
        :param provider_id:
        :return: Dictionary with provider_id as key and login_hash as value.
        """

        query = "SELECT login_hash, provider_id FROM user_services WHERE panel_id = :panel_id AND provider_id = :provider_id;"
        raw_results = self.connection.execute(
            text(query),
            {
                "panel_id": panel_id,
                "provider_id": provider_id,
            },
        ).mappings().all()
        return {raw_result["provider_id"]: raw_result["login_hash"] for raw_result in raw_results}

    def get_panels_by_provider_user_id(self, provider_id: int, user_id: int) -> list[Panel]:
        user_panel_query = """
        SELECT project.* FROM
            project
            LEFT JOIN user_services ON project.id = user_services.panel_id
        WHERE user_services.provider_user_id = :user_id AND user_services.provider_id = :provider_id
        """
        result = self.connection.execute(
            text(user_panel_query),
            {
                "provider_id": provider_id,
                "user_id": user_id,
            }
        ).mappings().all()
        return [Panel.model_validate(row) for row in result]

    @cachedmethod(lambda self: self.cache, key=partial(methodkey, "is_module_enabled"))
    def is_module_enabled(self, panel_id: int, module: PanelDefaultModules) -> bool:
        query = """
        SELECT count(*) as cnt FROM panel_modules
        WHERE panel_id = :panel_id AND module_id = :module_id AND status = :status;
        """

        count = self.connection.execute(
            text(query),
            {
                'panel_id': panel_id,
                'module_id': module,
                'status': PanelModulesStatus.ENABLED,
            },
        ).scalar_one()
        return count > 0
