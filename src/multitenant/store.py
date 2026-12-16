"""In-memory tenant-isolating store — simulates Postgres RLS, no database needed.

Part of Multi Tenant Database by Viprasol Tech Private Limited (https://viprasol.com).

This store is the offline analogue of the shared-table + row-level-security
strategy shipped in ``sql/``. Every read is implicitly filtered by the active
tenant, and every attempt to touch a row owned by another tenant raises
:class:`CrossTenantAccessError`. It exists so the isolation guarantees can be
proven by tests with no real database.
"""

from __future__ import annotations

import sqlite3
import threading
import uuid
from collections.abc import Iterator
from typing import Any

from multitenant.context import current_tenant
from multitenant.errors import CrossTenantAccessError
from multitenant.models import Record


class InMemoryTenantStore:
    """A SQLite-backed, tenant-isolating key/value collection.

    The store keeps a real (in-memory) SQLite table to model how the shared
    table looks on disk, but isolation is enforced in application code exactly
    the way a query layer enforces ``WHERE tenant_id = current_setting(...)``.
    """

    def __init__(self, *, table: str = "records") -> None:
        if not table.isidentifier():
            raise ValueError(f"invalid table name: {table!r}")
        self._table = table
        self._lock = threading.RLock()
        self._conn = sqlite3.connect(":memory:", check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute(
            f"CREATE TABLE {self._table} ("
            "  id TEXT PRIMARY KEY,"
            "  tenant_id TEXT NOT NULL,"
            "  data TEXT NOT NULL"
            ")"
        )
        self._conn.commit()

    # -- writes ---------------------------------------------------------------

    def insert(self, data: dict[str, Any], *, id: str | None = None) -> Record:
        """Insert a row owned by the active tenant.

        Raises :class:`CrossTenantAccessError` if ``id`` is already taken by
        another tenant's row, or :class:`sqlite3.IntegrityError` if the active
        tenant already has a row with that id.
        """
        import json

        tenant = current_tenant()
        record = Record(id=id or uuid.uuid4().hex, tenant_id=tenant.tenant_id, data=dict(data))
        with self._lock:
            try:
                self._conn.execute(
                    f"INSERT INTO {self._table} (id, tenant_id, data) VALUES (?, ?, ?)",
                    (record.id, record.tenant_id, json.dumps(record.data)),
                )
            except sqlite3.IntegrityError:
                self._conn.rollback()
                self._fetch_owned(record.id)  # raises if another tenant owns the id
                raise
            self._conn.commit()
        return record

    def update(self, id: str, data: dict[str, Any]) -> Record:
        """Replace the data of a row the active tenant owns."""
        import json

        tenant = current_tenant()
        existing = self._fetch_owned(id)  # raises if cross-tenant or missing
        updated = Record(id=existing.id, tenant_id=tenant.tenant_id, data=dict(data))
        with self._lock:
            self._conn.execute(
                f"UPDATE {self._table} SET data = ? WHERE id = ? AND tenant_id = ?",
                (json.dumps(updated.data), id, tenant.tenant_id),
            )
            self._conn.commit()
        return updated

    def delete(self, id: str) -> None:
        """Delete a row the active tenant owns."""
        tenant = current_tenant()
        self._fetch_owned(id)  # raises if cross-tenant or missing
        with self._lock:
            self._conn.execute(
                f"DELETE FROM {self._table} WHERE id = ? AND tenant_id = ?",
                (id, tenant.tenant_id),
            )
            self._conn.commit()

    # -- reads ----------------------------------------------------------------

    def get(self, id: str) -> Record:
        """Return a row by id, scoped to the active tenant.

        Raises :class:`CrossTenantAccessError` if the row exists but belongs to
        another tenant, or :class:`KeyError` if it does not exist at all for the
        active tenant.
        """
        return self._fetch_owned(id)

    def list(self) -> list[Record]:
        """Return every row owned by the active tenant."""
        tenant = current_tenant()
        with self._lock:
            rows = self._conn.execute(
                f"SELECT id, tenant_id, data FROM {self._table} WHERE tenant_id = ? ORDER BY id",
                (tenant.tenant_id,),
            ).fetchall()
        return [self._row_to_record(r) for r in rows]

    def count(self) -> int:
        """Count rows owned by the active tenant."""
        tenant = current_tenant()
        with self._lock:
            row = self._conn.execute(
                f"SELECT COUNT(*) AS n FROM {self._table} WHERE tenant_id = ?",
                (tenant.tenant_id,),
            ).fetchone()
        return int(row["n"])

    def __iter__(self) -> Iterator[Record]:
        return iter(self.list())

    # -- internals ------------------------------------------------------------

    def _fetch_owned(self, id: str) -> Record:
        tenant = current_tenant()
        with self._lock:
            row = self._conn.execute(
                f"SELECT id, tenant_id, data FROM {self._table} WHERE id = ?",
                (id,),
            ).fetchone()
        if row is None:
            raise KeyError(f"no record {id!r} for tenant {tenant.tenant_id!r}")
        if row["tenant_id"] != tenant.tenant_id:
            raise CrossTenantAccessError(
                acting_tenant=tenant.tenant_id,
                owner_tenant=row["tenant_id"],
                resource=f"{self._table}:{id}",
            )
        return self._row_to_record(row)

    @staticmethod
    def _row_to_record(row: sqlite3.Row) -> Record:
        import json

        return Record(
            id=row["id"],
            tenant_id=row["tenant_id"],
            data=json.loads(row["data"]),
        )
