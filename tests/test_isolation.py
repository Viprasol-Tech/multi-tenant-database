"""Cross-tenant isolation tests — proving one tenant cannot reach another's data.

Part of Multi Tenant Database by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

import sqlite3

import pytest

from multitenant import (
    CrossTenantAccessError,
    InMemoryTenantStore,
    NoTenantError,
    tenant_scope,
)


@pytest.fixture
def store() -> InMemoryTenantStore:
    return InMemoryTenantStore()


def test_insert_requires_a_tenant(store: InMemoryTenantStore) -> None:
    with pytest.raises(NoTenantError):
        store.insert({"x": 1})


def test_list_is_scoped_to_active_tenant(store: InMemoryTenantStore) -> None:
    with tenant_scope("acme"):
        store.insert({"n": 1})
        store.insert({"n": 2})
    with tenant_scope("globex"):
        store.insert({"n": 3})

    with tenant_scope("acme"):
        assert store.count() == 2
    with tenant_scope("globex"):
        assert store.count() == 1


def test_tenant_cannot_get_other_tenants_row(store: InMemoryTenantStore) -> None:
    with tenant_scope("acme"):
        rec = store.insert({"secret": "acme-only"})

    with tenant_scope("globex"), pytest.raises(CrossTenantAccessError) as exc:
        store.get(rec.id)
    assert exc.value.acting_tenant == "globex"
    assert exc.value.owner_tenant == "acme"


def test_tenant_cannot_update_other_tenants_row(store: InMemoryTenantStore) -> None:
    with tenant_scope("acme"):
        rec = store.insert({"v": 1})
    with tenant_scope("globex"), pytest.raises(CrossTenantAccessError):
        store.update(rec.id, {"v": 999})
    # acme's data is untouched.
    with tenant_scope("acme"):
        assert store.get(rec.id).data == {"v": 1}


def test_tenant_cannot_delete_other_tenants_row(store: InMemoryTenantStore) -> None:
    with tenant_scope("acme"):
        rec = store.insert({"v": 1})
    with tenant_scope("globex"), pytest.raises(CrossTenantAccessError):
        store.delete(rec.id)
    with tenant_scope("acme"):
        assert store.get(rec.id).id == rec.id


def test_missing_row_raises_keyerror_not_leak(store: InMemoryTenantStore) -> None:
    with tenant_scope("acme"), pytest.raises(KeyError):
        store.get("does-not-exist")


def test_list_never_returns_foreign_rows(store: InMemoryTenantStore) -> None:
    for t in ("acme", "globex", "initech"):
        with tenant_scope(t):
            store.insert({"owner": t})

    with tenant_scope("acme"):
        rows = store.list()
    assert len(rows) == 1
    assert all(r.tenant_id == "acme" for r in rows)


def test_iter_is_tenant_scoped(store: InMemoryTenantStore) -> None:
    with tenant_scope("acme"):
        store.insert({"n": 1})
    with tenant_scope("globex"):
        store.insert({"n": 2})
        owners = {r.tenant_id for r in store}
    assert owners == {"globex"}


def test_update_keeps_ownership(store: InMemoryTenantStore) -> None:
    with tenant_scope("acme"):
        rec = store.insert({"v": 1})
        updated = store.update(rec.id, {"v": 2})
        assert updated.tenant_id == "acme"
        assert store.get(rec.id).data == {"v": 2}


def test_delete_removes_only_for_owner(store: InMemoryTenantStore) -> None:
    with tenant_scope("acme"):
        rec = store.insert({"v": 1})
        store.delete(rec.id)
        assert store.count() == 0


def test_same_id_isolated_across_tenants(store: InMemoryTenantStore) -> None:
    # Two tenants can't collide because ids are unique per row, but a tenant
    # explicitly providing an id still cannot read across the boundary.
    with tenant_scope("acme"):
        store.insert({"v": "a"}, id="shared-1")
    with tenant_scope("globex"), pytest.raises(CrossTenantAccessError):
        store.get("shared-1")


def test_tenant_cannot_insert_over_other_tenants_id(store: InMemoryTenantStore) -> None:
    with tenant_scope("acme"):
        store.insert({"v": "a"}, id="shared-1")
    with tenant_scope("globex"):
        with pytest.raises(CrossTenantAccessError) as exc:
            store.insert({"v": "b"}, id="shared-1")
        assert store.count() == 0
    assert exc.value.acting_tenant == "globex"
    assert exc.value.owner_tenant == "acme"
    # acme's data is untouched.
    with tenant_scope("acme"):
        assert store.get("shared-1").data == {"v": "a"}


def test_duplicate_id_within_tenant_still_raises_integrity_error(
    store: InMemoryTenantStore,
) -> None:
    with tenant_scope("acme"):
        store.insert({"v": 1}, id="dup")
        with pytest.raises(sqlite3.IntegrityError):
            store.insert({"v": 2}, id="dup")
        assert store.get("dup").data == {"v": 1}


def test_isolation_holds_across_threads() -> None:
    import threading

    shared = InMemoryTenantStore()
    errors: list[BaseException] = []

    def worker(tenant: str) -> None:
        try:
            with tenant_scope(tenant):
                for i in range(50):
                    shared.insert({"i": i})
                assert shared.count() == 50
                assert all(r.tenant_id == tenant for r in shared.list())
        except BaseException as exc:  # surface failures to the main thread
            errors.append(exc)

    threads = [threading.Thread(target=worker, args=(f"t{i}",)) for i in range(4)]
    for th in threads:
        th.start()
    for th in threads:
        th.join()

    assert not errors
