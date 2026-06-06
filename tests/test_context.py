"""Tests for tenant context behaviour.

Part of Multi Tenant Database by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

import pytest

from multitenant import NoTenantError, TenantContext, current_tenant, tenant_scope
from multitenant.context import current_tenant_or_none


def test_no_tenant_raises() -> None:
    assert current_tenant_or_none() is None
    with pytest.raises(NoTenantError):
        current_tenant()


def test_tenant_scope_activates_and_restores() -> None:
    with tenant_scope("acme") as ctx:
        assert ctx.tenant_id == "acme"
        assert current_tenant().tenant_id == "acme"
    assert current_tenant_or_none() is None


def test_nested_scopes_restore_outer() -> None:
    with tenant_scope("acme"):
        with tenant_scope("globex"):
            assert current_tenant().tenant_id == "globex"
        assert current_tenant().tenant_id == "acme"


def test_scope_restores_on_error() -> None:
    with pytest.raises(ValueError, match="boom"), tenant_scope("acme"):
        raise ValueError("boom")
    assert current_tenant_or_none() is None


def test_empty_tenant_id_rejected() -> None:
    with pytest.raises(ValueError, match="non-empty"):
        TenantContext("   ")
