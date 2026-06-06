"""Tests for the strategy comparison metadata.

Part of Multi Tenant Database by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

from multitenant import TenancyStrategy, compare_strategies
from multitenant.strategies import get_profile


def test_all_three_strategies_present() -> None:
    profiles = compare_strategies()
    assert {p.strategy for p in profiles} == set(TenancyStrategy)
    assert len(profiles) == 3


def test_profiles_are_populated() -> None:
    for strat in TenancyStrategy:
        p = get_profile(strat)
        assert p.summary
        assert p.best_for
        assert p.isolation
