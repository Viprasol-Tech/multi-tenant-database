"""Multi Tenant Database — tenancy patterns for SaaS.

Part of Multi Tenant Database by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

from multitenant.context import TenantContext, current_tenant, tenant_scope
from multitenant.errors import (
    CrossTenantAccessError,
    MultiTenantError,
    NoTenantError,
)
from multitenant.models import Record
from multitenant.store import InMemoryTenantStore
from multitenant.strategies import TenancyStrategy, compare_strategies

__all__ = [
    "CrossTenantAccessError",
    "InMemoryTenantStore",
    "MultiTenantError",
    "NoTenantError",
    "Record",
    "TenancyStrategy",
    "TenantContext",
    "compare_strategies",
    "current_tenant",
    "tenant_scope",
]

__version__ = "0.1.0"
