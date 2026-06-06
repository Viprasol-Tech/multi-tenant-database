"""The three multi-tenancy strategies, described and compared.

Part of Multi Tenant Database by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class TenancyStrategy(StrEnum):
    """The canonical ways to isolate tenants in a relational database."""

    SHARED_TABLE_RLS = "shared_table_rls"
    SCHEMA_PER_TENANT = "schema_per_tenant"
    DATABASE_PER_TENANT = "database_per_tenant"


@dataclass(frozen=True, slots=True)
class StrategyProfile:
    """A qualitative profile of one tenancy strategy."""

    strategy: TenancyStrategy
    isolation: str
    cost_per_tenant: str
    onboarding: str
    blast_radius: str
    best_for: str
    summary: str


_PROFILES: dict[TenancyStrategy, StrategyProfile] = {
    TenancyStrategy.SHARED_TABLE_RLS: StrategyProfile(
        strategy=TenancyStrategy.SHARED_TABLE_RLS,
        isolation="logical (row-level security)",
        cost_per_tenant="lowest",
        onboarding="instant (insert a row)",
        blast_radius="high — one table holds everyone",
        best_for="many small tenants, B2B SaaS at scale",
        summary=(
            "One set of tables with a tenant_id column. Postgres RLS policies "
            "filter every query by current_setting('app.tenant_id'). Cheapest "
            "and simplest to operate; correctness depends on RLS being enforced."
        ),
    ),
    TenancyStrategy.SCHEMA_PER_TENANT: StrategyProfile(
        strategy=TenancyStrategy.SCHEMA_PER_TENANT,
        isolation="strong (separate schema namespace)",
        cost_per_tenant="medium",
        onboarding="fast (CREATE SCHEMA + migrate)",
        blast_radius="medium — bounded to one schema",
        best_for="hundreds of mid-size tenants needing per-tenant tuning",
        summary=(
            "Each tenant gets its own schema with identical tables. Connections "
            "set search_path to the tenant schema. Cleaner isolation than RLS, "
            "but migrations must fan out across every schema."
        ),
    ),
    TenancyStrategy.DATABASE_PER_TENANT: StrategyProfile(
        strategy=TenancyStrategy.DATABASE_PER_TENANT,
        isolation="strongest (physical database)",
        cost_per_tenant="highest",
        onboarding="slow (provision a database)",
        blast_radius="lowest — fully isolated",
        best_for="few large/regulated tenants, data-residency needs",
        summary=(
            "Each tenant gets a dedicated database (or cluster). Maximum "
            "isolation and per-tenant backup/restore, at the cost of "
            "provisioning, connection-pool, and migration overhead."
        ),
    ),
}


def get_profile(strategy: TenancyStrategy) -> StrategyProfile:
    """Return the profile for a single strategy."""
    return _PROFILES[strategy]


def compare_strategies() -> list[StrategyProfile]:
    """Return all strategy profiles in canonical order."""
    return [_PROFILES[s] for s in TenancyStrategy]
