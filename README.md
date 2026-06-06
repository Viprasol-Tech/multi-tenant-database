<p align="center"><img src="docs/assets/logo.png" width="120"></p>

# Multi Tenant Database

> Multi-tenant database patterns for SaaS — RLS, schema-per-tenant, and database-per-tenant, with tenant isolation enforced in code and proven by offline tests.

*Built and maintained by [Viprasol Tech](https://viprasol.com) — Fintech Experts. Full-Stack Builders.*

<p align="center">
  <a href="https://github.com/Viprasol-Tech/multi-tenant-database/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/Viprasol-Tech/multi-tenant-database/ci.yml?branch=main&style=flat-square" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/python-3.11%2B-blue?style=flat-square" alt="Python">
  <a href="https://github.com/astral-sh/ruff"><img src="https://img.shields.io/badge/code%20style-ruff-261230?style=flat-square" alt="ruff"></a>
  <a href="https://t.me/viprasol_help"><img src="https://img.shields.io/badge/Telegram-chat-2CA5E0?style=flat-square&logo=telegram" alt="Telegram"></a>
  <a href="https://github.com/Viprasol-Tech/multi-tenant-database/stargazers"><img src="https://img.shields.io/github/stars/Viprasol-Tech/multi-tenant-database?style=flat-square" alt="Stars"></a>
</p>

Picking — and correctly implementing — a tenancy model is the highest-leverage architecture decision a SaaS makes. This project implements and contrasts the three canonical strategies, ships real Postgres RLS DDL, and gives you a tenant-aware query layer whose isolation guarantees are proven by tests that run with **no database at all**.

## ✨ Features

- 🔐 **Tenant isolation by construction** — every read is scoped to the active tenant; cross-tenant access raises, never leaks.
- 🧭 **Ambient `TenantContext`** — contextvar-based, thread- and async-safe, with nesting and guaranteed restore.
- 🗃️ **Three strategies, one repo** — shared-table + RLS, schema-per-tenant, database-per-tenant.
- 🐘 **Real Postgres RLS SQL** — production DDL and `FORCE ROW LEVEL SECURITY` policies in `/sql`.
- 🧪 **Offline-first** — an in-memory enforcing store means 19 isolation tests run with zero infra.
- 🔌 **Lazy psycopg backend** — bind `app.tenant_id` to a live session only when you actually have a DB.
- 📊 **Strategy comparison API** — programmatic profiles for isolation, cost, blast radius, and fit.
- 🧰 **Strict tooling** — ruff, mypy `--strict`, pytest, multi-OS CI.
- 🐳 **Docker + compose** — Postgres ready for real-world use.
- 📦 **Single-source packaging** — hatchling, typed (`py.typed`), `pip install`-able.

## 🚀 Quickstart

```bash
git clone https://github.com/Viprasol-Tech/multi-tenant-database
cd multi-tenant-database
pip install -e ".[dev]"

python examples/demo.py        # runs fully offline
python -m pytest               # 19 isolation tests, no database
```

## 🧩 Strategy comparison

| Strategy | Isolation | Cost / tenant | Onboarding | Blast radius | Best for |
| --- | --- | --- | --- | --- | --- |
| **Shared table + RLS** | Logical (row-level security) | Lowest | Instant (insert a row) | High — one table holds everyone | Many small tenants, B2B SaaS at scale |
| **Schema per tenant** | Strong (schema namespace) | Medium | Fast (`CREATE SCHEMA` + migrate) | Medium — bounded to a schema | Hundreds of mid-size tenants |
| **Database per tenant** | Strongest (physical DB) | Highest | Slow (provision a database) | Lowest — fully isolated | Few large/regulated tenants, data residency |

## 🛠️ Usage

```python
from multitenant import InMemoryTenantStore, tenant_scope, CrossTenantAccessError

store = InMemoryTenantStore()

with tenant_scope("acme"):
    invoice = store.insert({"invoice": "ACME-001", "amount": 4200})

with tenant_scope("globex"):
    store.count()                 # -> 0, globex sees none of acme's rows
    try:
        store.get(invoice.id)     # cross-tenant read
    except CrossTenantAccessError as exc:
        print(exc)                # blocked
```

For a real database, apply the SQL in [`sql/`](sql/) and bind the tenant per request:

```python
from multitenant import tenant_scope
from multitenant.postgres import connect, bind_tenant

with connect("postgresql://app_user@localhost/app") as conn, tenant_scope("acme"):
    bind_tenant(conn)             # SET app.tenant_id -> RLS policies apply
    # ... tenant-scoped queries ...
```

## 🗺️ Roadmap

- [x] Shared-table + RLS strategy with real DDL
- [x] Schema-per-tenant and database-per-tenant DDL
- [x] Tenant context + isolation-enforcing store
- [x] Offline isolation test suite
- [ ] Async query-layer adapters
- [ ] Migration fan-out helper for schema-per-tenant
- [ ] Connection-pool router for database-per-tenant

## 🤝 Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) and our [Code of Conduct](CODE_OF_CONDUCT.md).

## 📬 Contact — Viprasol Tech Private Limited

- 🌐 Website: [viprasol.com](https://viprasol.com)
- ✉️ Email: [support@viprasol.com](mailto:support@viprasol.com)
- 💬 Telegram: [t.me/viprasol_help](https://t.me/viprasol_help) · 📱 WhatsApp: +91 96336 52112
- 🐙 GitHub: [@Viprasol-Tech](https://github.com/Viprasol-Tech) · 💼 [LinkedIn](https://www.linkedin.com/in/viprasol/) · 𝕏 [@viprasol](https://twitter.com/viprasol)

> *Viprasol Tech — fintech software, algorithmic trading systems, MT4/MT5 bots, AI voice agents, and B2B SaaS. Need a custom build? [Get in touch](mailto:support@viprasol.com).*

## License

MIT © 2025 Viprasol Tech Private Limited — see [LICENSE](LICENSE).
