"""Optional Postgres backend — binds the active tenant to an RLS session.

Part of Multi Tenant Database by Viprasol Tech Private Limited (https://viprasol.com).

``psycopg`` is imported lazily so the package installs and tests run fully
offline. Import this module only when you have a real database; calling
:func:`connect` without ``psycopg`` installed raises a clear error.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from multitenant.context import current_tenant

if TYPE_CHECKING:  # pragma: no cover - typing only
    from psycopg import Connection  # type: ignore[import-not-found]


def _require_psycopg() -> Any:
    try:
        import psycopg
    except ModuleNotFoundError as exc:  # pragma: no cover - environment dependent
        raise RuntimeError(
            "psycopg is required for the Postgres backend; install with "
            "'pip install multi-tenant-database[postgres]'"
        ) from exc
    return psycopg


def connect(dsn: str, **kwargs: Any) -> Connection[Any]:
    """Open a psycopg connection (thin wrapper that lazy-imports psycopg)."""
    psycopg = _require_psycopg()
    return psycopg.connect(dsn, **kwargs)


def bind_tenant(conn: Connection[Any]) -> None:
    """Set ``app.tenant_id`` on the connection so RLS policies apply.

    Run this after opening a connection and before issuing tenant queries. It
    uses ``set_config(..., is_local => true)`` so the binding is scoped to the
    current transaction.
    """
    tenant = current_tenant()
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id', %s, true)", (tenant.tenant_id,))
