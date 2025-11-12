# Вывести всех предков услуги вплоть до корневой
UPWARD_CHAIN_QUERY = """
WITH RECURSIVE services_tree AS (
    SELECT
        id,
        panel_id,
        service_id,
        parent_panel_id,
        parent_service_id,
        0 AS depth
    FROM panel_services_relations
    WHERE panel_id = :panel_id AND service_id = :service_id

    UNION ALL

    SELECT
        psr.id,
        psr.panel_id,
        psr.service_id,
        psr.parent_panel_id,
        psr.parent_service_id,
        st.depth - 1 AS depth
    FROM panel_services_relations psr
    INNER JOIN services_tree st ON (
        psr.panel_id = st.parent_panel_id
        AND psr.service_id = st.parent_service_id
    )
    WHERE st.parent_panel_id IS NOT NULL
)
SELECT
    id,
    panel_id,
    service_id,
    parent_panel_id,
    parent_service_id,
    depth
FROM services_tree
ORDER BY depth DESC;
"""


# Вывести всё дерево по услуге: и предков, и зависимые
TREE_QUERY_WITH_PARENTS = """
WITH RECURSIVE
-- Шаг 1: поднимаемся вверх от заданной услуги к корню (depth < 0)
upward_chain AS (
    -- Начальная точка: заданная услуга (depth = 0)
    SELECT
        id,
        panel_id,
        service_id,
        parent_panel_id,
        parent_service_id,
        0 AS depth  -- depth = 0 для исходной услуги
    FROM panel_services_relations
    WHERE panel_id = :panel_id AND service_id = :service_id

    UNION ALL

    -- Поднимаемся к родителю (depth уменьшается)
    SELECT
        psr.id,
        psr.panel_id,
        psr.service_id,
        psr.parent_panel_id,
        psr.parent_service_id,
        uc.depth - 1 AS depth
    FROM panel_services_relations psr
    INNER JOIN upward_chain uc ON (
        psr.panel_id = uc.parent_panel_id
        AND psr.service_id = uc.parent_service_id
    )
    WHERE NOT (uc.parent_panel_id IS NULL OR uc.parent_panel_id = 0)  -- остановка на корне
        AND uc.depth > -:up_limit
),
-- Шаг 2: спускаемся вниз от заданной услуги к потомкам (depth > 0)
downward_tree AS (
    -- Начинаем с заданной услуги (depth = 0)
    SELECT
        id,
        panel_id,
        service_id,
        parent_panel_id,
        parent_service_id,
        0 AS depth
    FROM panel_services_relations
    WHERE panel_id = :panel_id AND service_id = :service_id

    UNION ALL

    -- Добавляем потомков (depth увеличивается)
    SELECT
        psr.id,
        psr.panel_id,
        psr.service_id,
        psr.parent_panel_id,
        psr.parent_service_id,
        dt.depth + 1 AS depth
    FROM panel_services_relations psr
    INNER JOIN downward_tree dt ON (
        psr.parent_panel_id = dt.panel_id
        AND psr.parent_service_id = dt.service_id
    )
)
-- Финальный результат: объединяем два дерева
SELECT
    id,
    panel_id,
    service_id,
    parent_panel_id,
    parent_service_id,
    depth
FROM (
    -- Берём все записи из upward_chain (включая depth = 0)
    SELECT * FROM upward_chain
    UNION ALL
    -- Берём только потомков (depth > 0) из downward_tree
    SELECT * FROM downward_tree WHERE depth > 0
) AS full_tree
ORDER BY depth, panel_id, service_id;
"""
