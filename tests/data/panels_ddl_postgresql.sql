CREATE TABLE panel_services_relations (
    id SERIAL PRIMARY KEY,
    panel_id INTEGER NOT NULL,
    service_id INTEGER NOT NULL,
    parent_panel_id INTEGER NULL,
    parent_service_id INTEGER NULL,
    parent_provider_id INTEGER NULL,
    parent_provider_type INTEGER NULL
);

CREATE UNIQUE INDEX panel_services_relations_panel_id_service_id_idx
ON panel_services_relations (panel_id, service_id);
