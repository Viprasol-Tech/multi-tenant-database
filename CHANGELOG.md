# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and this project adheres
to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2025-01-01

### Added

- `TenantContext` with contextvar-based ambient tenant and `tenant_scope()`.
- `InMemoryTenantStore` — SQLite-backed, isolation-enforcing offline store.
- `CrossTenantAccessError` raised on any cross-tenant read or mutation.
- Strategy comparison API (`compare_strategies`, `TenancyStrategy`).
- Real Postgres DDL + RLS for shared-table, schema-per-tenant, and
  database-per-tenant strategies in `sql/`.
- Optional lazy-imported psycopg backend (`bind_tenant`).
- Offline isolation test suite, runnable demo, Docker, and CI.

[0.1.0]: https://github.com/Viprasol-Tech/multi-tenant-database/releases/tag/v0.1.0
