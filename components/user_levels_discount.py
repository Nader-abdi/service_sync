import decimal

from sqlalchemy import Connection, text

USER_LEVELS_MODULE_ID = 10
MODULE_STATUS_ENABLED = 1


def get_user_level_discount(connection: Connection, users_spent: float, panel_db: str) -> decimal.Decimal | None:
    user_levels_query = text(f"SELECT total_spent, discount FROM `{panel_db}`.`user_levels` ORDER BY `total_spent` ASC")

    user_levels = connection.execute(user_levels_query).mappings().all()
    if not user_levels:
        return None

    user_level = user_levels[0]
    for level in user_levels:
        if users_spent < level['total_spent']:
            break
        user_level = level

    return decimal.Decimal(user_level['discount'])


def is_levels_module_active(connection: Connection, panel_id: int, database: str = 'panels') -> bool:
    query = f"""
    SELECT count(*) as cnt FROM {database}.panel_modules
    WHERE panel_id = :panel_id AND module_id = :module_id AND status = :status;
    """

    result = connection.execute(
        text(query),
        {
            'panel_id': panel_id,
            'module_id': USER_LEVELS_MODULE_ID,
            'status': MODULE_STATUS_ENABLED
        },
    ).mappings().one()
    return bool(result) and result.get('cnt', 0) > 0
