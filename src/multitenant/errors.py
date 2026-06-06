"""Error types for tenant isolation.

Part of Multi Tenant Database by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations


class MultiTenantError(Exception):
    """Base class for all multi-tenant errors."""


class NoTenantError(MultiTenantError):
    """Raised when an operation needs a tenant but none is active."""


class CrossTenantAccessError(MultiTenantError):
    """Raised when a tenant tries to read or mutate another tenant's data."""

    def __init__(self, acting_tenant: str, owner_tenant: str, resource: str) -> None:
        self.acting_tenant = acting_tenant
        self.owner_tenant = owner_tenant
        self.resource = resource
        super().__init__(
            f"tenant {acting_tenant!r} may not access {resource!r} owned by tenant {owner_tenant!r}"
        )
