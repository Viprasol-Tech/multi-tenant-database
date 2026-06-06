"""Runnable demo — tenant isolation with zero database required.

Part of Multi Tenant Database by Viprasol Tech Private Limited (https://viprasol.com).

Run:  python examples/demo.py
"""

from __future__ import annotations

from multitenant import (
    CrossTenantAccessError,
    InMemoryTenantStore,
    compare_strategies,
    tenant_scope,
)


def main() -> None:
    store = InMemoryTenantStore()

    with tenant_scope("acme"):
        secret = store.insert({"invoice": "ACME-001", "amount": 4200})
        print(f"[acme] inserted {secret.id}")
        print(f"[acme] sees {store.count()} record(s)")

    with tenant_scope("globex"):
        store.insert({"invoice": "GLOBEX-001", "amount": 99})
        print(f"[globex] sees {store.count()} record(s)")
        try:
            store.get(secret.id)
        except CrossTenantAccessError as exc:
            print(f"[globex] blocked: {exc}")

    print("\nStrategy comparison:")
    for profile in compare_strategies():
        print(
            f"  - {profile.strategy.value}: {profile.isolation} isolation, "
            f"best for {profile.best_for}"
        )


if __name__ == "__main__":
    main()
