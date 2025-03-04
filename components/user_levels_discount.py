import decimal
from typing import Any

from mysql.connector.cursor import MySQLCursorDict

USER_LEVELS_MODULE_ID = 10
MODULE_STATUS_ENABLED = 1


def get_user_level_discount(cursor: MySQLCursorDict, users_spent: float, panel_db: str) -> decimal.Decimal | None:
    user_levels_query = f"SELECT total_spent, discount FROM `{panel_db}`.`user_levels` ORDER BY `total_spent` ASC"

    cursor.execute(user_levels_query)
    user_levels: list[dict[str, Any]] = cursor.fetchall()  # type: ignore[assignment]
    if not user_levels:
        return None

    user_level = user_levels[0]
    for level in user_levels:
        if users_spent < level['total_spent']:
            break
        user_level = level

    return decimal.Decimal(user_level['discount'])


def is_levels_module_active(cursor: MySQLCursorDict, panel_id: int, database: str = 'panels') -> bool:
    query = f"""
    SELECT count(*) as cnt FROM `{database}`.`panel_modules`
    WHERE panel_id=%(panel_id)s AND module_id=%(module_id)s AND status=%(status)s;
    """

    cursor.execute(query, {
        'panel_id': panel_id,
        'module_id': USER_LEVELS_MODULE_ID,
        'status': MODULE_STATUS_ENABLED
    })
    result: dict[str, int] = cursor.fetchone()  # type: ignore[assignment]
    return bool(result) and result.get('cnt', 0) > 0
