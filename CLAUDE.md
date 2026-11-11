# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this service does

Keeps service attributes (price, min/max, increment, status, cancel, refill) of *reseller* panels in sync with
the *provider* panel they buy from. Panels form a multi-level reselling graph: panel B resells panel A's service,
panel C resells B's, etc. When a service changes anywhere, every dependent service down the tree must be recomputed.

## Commands

```bash
uv sync --all-extras --dev            # install (Python is pinned to >=3.14.10, <3.15)

uv run pytest                          # all tests (pyproject addopts: --cov --junitxml=./pytest.xml)
uv run pytest tests/unit               # unit only – no DB needed
uv run pytest tests/integration/sync/test_update_service_tree.py::test_name
uv run pytest -k refill -p no:cacheprovider --no-cov

uv run ruff check .                    # lint (line-length 127; `T` = no print())
uv run mypy .                          # typing (disallow_untyped_defs; tests/ excluded)

# CLI (typer; command names are kebab-cased)
uv run python service_sync_cli.py sync-services                    # long-running Kafka consumers
uv run python service_sync_cli.py sync-one-service PANEL_ID SERVICE_ID [--full-update]
uv run python service_sync_cli.py services-data-sync-checker [--insert-sync-tasks] [--max-refill-only-sync-tasks N]
```

`sync-services` is the long-running process deployed in production (under systemd, watchdog-supervised — see
`ThreadsObserver` below). `--loglevel` is accepted but overridden to `ERROR` in `service_sync_cli.py` `callback()`.

### Integration tests require real databases

`tests/integration/**` needs MySQL 5.7 on `127.0.0.1:3306` (`root`/`root`) and PostgreSQL on `127.0.0.1:5432`
(`postgres`/`postgres`), plus the `mysql` and `psql` **client binaries on PATH** — [tests/helpers/dump.py](tests/helpers/dump.py)
loads DDL/fixtures by shelling out. Fixtures create and drop real databases (`test_panels`, `panel__panel_1`,
`panel__panel_2`, …), so a crashed run can leave them behind; drop them manually before re-running.
[tests/integration/conftest.py](tests/integration/conftest.py) mutates the global `config` dict at import time
(databases → `test_panels`, fixed `master_key`).

## Configuration

[config/utils.py](config/utils.py) picks the first that exists: `config/config-local.json` (gitignored local
override) → `/var/www/cfg/config.json` (production) → `config/config-example.json`, which is therefore the only
in-repo schema reference.
`config.config` is a plain dict loaded at import; sections are validated ad hoc with `DBConfigMySQL` /
`DBConfigPostgres` at use sites. A local override must spell the broker section `kafka_cluster` —
that is the key [components/workers/service_sync.py](components/workers/service_sync.py) reads.

## Data layout (three stores, all raw SQL)

There is no ORM mapping — every query is `sqlalchemy.text()` and rows are validated into pydantic models.
Values are always bound (`:param`); **database names are f-string-interpolated** because they are per-panel and come
from the DB itself (`project.db`). Keep that split when adding queries.

1. **MySQL "main" DB** — cross-panel metadata: `project` (panels; `db` column names that panel's own database, `act` is
   `ProjectStatus`), `additional_services` (a panel's provider connections; `type=1` means another Perfect Panel),
   `user_services` (the reseller's encrypted API key per provider — `login_hash`), `panel_modules`
   and `exchange_rates`.
2. **MySQL per-panel DBs** (`panel__*`) — `services`, `category`, `users`, `user_prices`, `user_levels`,
   `services_updates`. Reached as `` `{panel.db}`.services `` over the *same* connection.
3. **PostgreSQL** — `panel_services_relations`: the reseller edge list (`panel_id`,`service_id` →
   `parent_panel_id`,`parent_service_id`,`parent_provider_id`). Trees are read with the recursive CTE in
   [components/repositories/service_relations.py](components/repositories/service_relations.py), which carries a
   `visited_ids` array for cycle safety and ends in `FOR NO KEY UPDATE` — the row lock that serializes concurrent
   syncs of the same subtree, so it must stay inside the request transaction.

Panel-side users are resolved by decrypting `user_services.login_hash` (`pp_python_libs.crypto`, `CRYPTO_CONFIG`) and
matching `users.apikey_hash` in the provider's DB — that user record carries the discount used for pricing.

## Two entry points, two different mechanisms

### 1. Event-driven sync (`sync-services`)

[components/workers/service_sync.py](components/workers/service_sync.py): 5 threads, each its own Kafka `Consumer` on
`panel-service-updates` (group `panel-service-updates-consumer`, offsets committed manually). Per message:
one MySQL connection + one PG connection, repositories wired into `ServiceSync`, and **the whole event runs in a single
MySQL transaction** (`with connection.begin()`). Offsets are committed after success *and* after unexpected exceptions
(deliberate, to avoid an infinite redelivery loop) — a failed event is dropped, not retried. `rates_cache` (TTL 60s) is
shared across threads; `panels_cache` (LRU) is per message and cleared in `finally`.

`PanelServiceUpdateEvent` has two shapes ([components/models/kafka.py](components/models/kafka.py)):
- `service_id` set → sync that service's subtree.
- `user_id` + `provider_id` set → fan-out: find every service that user resells and re-produce one per-service event
  back onto the topic (one API key can belong to several buying panels).

[components/services/service_sync.py](components/services/service_sync.py) is the core. `update_services_in_tree`
walks the tree depth-first (`ServiceTree.__iter__`) and **prunes**: a node added to `skipped_nodes` causes its whole
subtree to be skipped, which happens when the panel is inactive, the service is missing/deleted, the
provider/provider-service IDs disagree with the relation row, the user can't be resolved, or *the service needed no
update* — the last one is the load-shedding optimization, disabled by `full_update=True`.

Per node the update is: `is_update_required` (compare every synced attribute; cheap no-op detection) →
`prepare_update_fields` (each `auto_*` flag on the panel service, gated by the provider's `service_auto_*` flags,
decides whether that field is copied) → `UPDATE` → re-read → two logs: `services_updates` rows for the panel's own
"Updates" module ([components/services/service_updates_logs.py](components/services/service_updates_logs.py), only if
module 7 is enabled) and a `SyncDetailsLog` to Kafka `sync_details_log_sink` (a Kafka-connector sink topic; the name
**must** stay `{clickhouse_table}_sink`).

Pricing chain ([components/services/service_price_calculator.py](components/services/service_price_calculator.py)):
provider's price → discount, priority `user_prices` custom rate → user discount → user-level discount (first match
wins, they don't stack) → `provider_rate` → currency conversion if the two panels differ
([components/services/converter.py](components/services/converter.py), stored in `provider_rate_converted`) →
reseller's own `price` via `calculate_auto_price` (`+percent`, `+fixed`, rounded **ROUND_CEILING** at
`panel.service_auto_rate_format` so markup never rounds down).

### 2. Drift checker (`services-data-sync-checker`)

[components/service_sync_checker/services_data_sync_checker.py](components/service_sync_checker/services_data_sync_checker.py):
Safety net for events that were lost or failed: a stateless full rescan of every active panel × internal provider,
pairing panel/provider services in one SQL join (it does *not* use the PG relation tree). It recomputes the expected
values with the same `ServiceSync`/`ServicePriceCalculator` static methods and reports every mismatch to Kafka
`panel_service_sync_errors`; with `--insert-sync-tasks` it also produces a `PanelServiceUpdateEvent`
(`type=ServiceSyncType.SERVICE_SYNC_CHECKER`, rooted at the *provider's* panel and service) onto
`panel-service-updates` — i.e. re-triggers the sync worker above. `main()` holds **one connection** for the whole
scan but opens **one transaction per panel** (`with connection.begin()` in the panel loop), so every read about a
panel comes from one snapshot and no snapshot outlives the panel it was taken for. Keep the single connection:
connection-per-panel was measured and reverted (PY-1678, e6ce131 → d0e4a7c). `SyncTaskLimiter`
caps how many *refill-only* mismatches are re-triggered per run (`MAX_REFILL_ONLY_SYNC_TASKS_PER_RUN = 20000`) so a
large backlog drains over several runs instead of flooding the topic; price/act/cancel mismatches are never capped.
Wrapped in a Sentry cron `monitor`.

## Conventions worth keeping

- Comparison/derivation logic lives as `@staticmethod`/`@classmethod` on `ServiceSync` (`resolve_refill_update`,
  `resolve_service_status`, `should_sync_cancel`, …) precisely so the checker can reuse it without a full sync
  context. Change the rule in one place and both paths follow — unit tests in
  [tests/unit/test_service_sync_refill.py](tests/unit/test_service_sync_refill.py) pin these directly.
- Repositories take an existing `Connection` (never an engine), so the caller decides the transaction scope: one
  transaction per event in the worker, one per panel in the checker. Both use a context manager
  (`connection.begin()` / `engine.begin()`) — no code below the entry point calls `commit()`.
- Graceful shutdown is `GLOBAL_STOP_EVENT` ([components/events.py](components/events.py)); loops must poll it and use
  `GLOBAL_STOP_EVENT.wait(n)` instead of `sleep`. `ThreadsObserver` pings the systemd watchdog and is a no-op off Linux
  (`cysystemd` is a Linux-only dependency).
- ddtrace is enabled by the `import ddtrace.auto` inside the CLI callback; spans use `service=DD_SERVICE`.
