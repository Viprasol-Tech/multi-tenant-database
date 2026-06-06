# Security Policy

## Reporting a vulnerability

Tenant isolation is a security boundary. If you find a way for one tenant to
read or mutate another tenant's data — or any other vulnerability — please
report it privately.

- ✉️ Email: [support@viprasol.com](mailto:support@viprasol.com)
- 💬 Telegram: [t.me/viprasol_help](https://t.me/viprasol_help)

Please do **not** open a public issue for security reports. We aim to acknowledge
within 72 hours and will keep you updated through resolution.

## Supported versions

| Version | Supported |
| ------- | --------- |
| 0.1.x   | ✅        |

## Scope notes

The in-memory store enforces isolation in application code. In production,
defense-in-depth means also enabling Postgres RLS (`sql/01_shared_table_rls.sql`)
with `FORCE ROW LEVEL SECURITY` and running the app under a least-privileged role.
