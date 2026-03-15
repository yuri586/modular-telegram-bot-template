from __future__ import annotations

import pytest

import config


def test_preflight_allows_booking_when_admin_ids_present(monkeypatch):
    monkeypatch.setattr(config.settings, "ENABLE_BOOKING", True)
    monkeypatch.setattr(config.settings, "ADMIN_IDS", {123456})

    config.validate_startup_preflight()


def test_preflight_blocks_booking_without_admin_ids(monkeypatch):
    monkeypatch.setattr(config.settings, "ENABLE_BOOKING", True)
    monkeypatch.setattr(config.settings, "ADMIN_IDS", set())

    with pytest.raises(
        RuntimeError,
        match="Booking launch preflight failed: ENABLE_BOOKING=1 requires ADMIN_IDS to be configured.",
    ):
        config.validate_startup_preflight()


def test_preflight_allows_non_booking_mode_without_admin_ids(monkeypatch):
    monkeypatch.setattr(config.settings, "ENABLE_BOOKING", False)
    monkeypatch.setattr(config.settings, "ADMIN_IDS", set())

    config.validate_startup_preflight()