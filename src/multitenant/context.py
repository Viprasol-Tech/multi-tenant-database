"""Tenant context — ambient, thread/async-safe current tenant.

Part of Multi Tenant Database by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar, Token
from dataclasses import dataclass

from multitenant.errors import NoTenantError

_current: ContextVar[TenantContext | None] = ContextVar("multitenant_current", default=None)


@dataclass(frozen=True, slots=True)
class TenantContext:
    """Identity of the tenant a unit of work is executing for.

    ``tenant_id`` is the isolation boundary; it maps to the value bound to the
    Postgres session GUC ``app.tenant_id`` that row-level-security policies read.
    """

    tenant_id: str
    schema: str | None = None
    database: str | None = None

    def __post_init__(self) -> None:
        if not self.tenant_id or not self.tenant_id.strip():
            raise ValueError("tenant_id must be a non-empty string")

    def activate(self) -> Token[TenantContext | None]:
        """Bind this context as current; returns a token to restore later."""
        return _current.set(self)


def current_tenant() -> TenantContext:
    """Return the active tenant, or raise :class:`NoTenantError`."""
    ctx = _current.get()
    if ctx is None:
        raise NoTenantError("no tenant is active; enter a tenant_scope() first")
    return ctx


def current_tenant_or_none() -> TenantContext | None:
    """Return the active tenant or ``None`` if none is bound."""
    return _current.get()


@contextmanager
def tenant_scope(tenant: str | TenantContext, **kwargs: str) -> Iterator[TenantContext]:
    """Activate a tenant for the duration of the ``with`` block.

    Accepts either a tenant id string or a :class:`TenantContext`. Nesting is
    supported; the previous context is restored on exit even if an error is
    raised.
    """
    ctx = tenant if isinstance(tenant, TenantContext) else TenantContext(tenant, **kwargs)
    token = ctx.activate()
    try:
        yield ctx
    finally:
        _current.reset(token)
