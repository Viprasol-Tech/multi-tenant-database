"""Data models for the tenant-aware store.

Part of Multi Tenant Database by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True, slots=True)
class Record:
    """A row stamped with the tenant that owns it.

    The ``tenant_id`` mirrors the ``tenant_id`` column used by the shared-table
    row-level-security strategy. The store never returns a record whose
    ``tenant_id`` differs from the active tenant.
    """

    id: str
    tenant_id: str
    data: dict[str, Any] = field(default_factory=dict)
