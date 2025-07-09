import decimal

from sqlalchemy import Connection, text

from components.enums import PanelDefaultModules, PanelModulesStatus
from components.models.panel import UserLevel


class UserLevelRepository:
    panel_id: int
    panel_db: str

    def __init__(
            self,
            panel_id: int,
            panel_db: str,
            connection: Connection,
    ) -> None:
        self.panel_id = panel_id
        self.panel_db = panel_db
        self.connection = connection

    def is_user_level_system_enabled(self) -> bool:
        query = """
        SELECT count(*) as cnt FROM panel_modules
        WHERE panel_id = :panel_id AND module_id = :module_id AND status = :status;
        """

        count = self.connection.execute(
            text(query),
            {
                'panel_id': self.panel_id,
                'module_id': PanelDefaultModules.USER_LEVEL_SYSTEM,
                'status': PanelModulesStatus.ENABLED,
            },
        ).scalar_one()
        return count > 0

    def get_assigned_level_for_user(self, user_spent: decimal.Decimal) -> UserLevel:
        user_levels = self.get_user_levels()
        user_level = self.determine_level_for_user(user_spent, user_levels)
        return user_level

    @staticmethod
    def determine_level_for_user(
            user_spent: decimal.Decimal,
            user_levels: list[UserLevel],
    ) -> UserLevel:
        user_level = user_levels[0]

        for level in user_levels:
            if user_spent < level.total_spent:
                break
            user_level = level

        return user_level


    def get_user_levels(self) -> list[UserLevel]:
        user_levels_query = text(
            f"SELECT id, total_spent, discount FROM `{self.panel_db}`.`user_levels` ORDER BY `total_spent` ASC"
        )
        user_levels = [UserLevel(**row) for row in self.connection.execute(user_levels_query).mappings()]
        return user_levels
