"""Tests for the staged polling of the CLAGE coordinator."""

import pytest
from homeassistant.helpers.update_coordinator import UpdateFailed

import custom_components.clage_homeserver as integration
from custom_components.clage_homeserver.const import DOMAIN

from .fake_clage import FakeClageHomeServer


class FakeHass:
    """Minimal hass object for testing the state fetcher."""

    def __init__(self, homeservers):
        self.data = {DOMAIN: {"api": homeservers}}

    async def async_add_executor_job(self, func, *args):
        return func(*args)


async def test_polling_intervals(monkeypatch):
    """Test that status, setup and totals use separate intervals."""
    clock = {"now": 0.0}
    monkeypatch.setattr(integration, "monotonic", lambda: clock["now"])

    api = FakeClageHomeServer()
    fetcher = integration.HomeserverStateFetcher(FakeHass({"test": api}))

    data = await fetcher.fetch_states()
    assert api.calls["status"] == 1
    assert api.calls["setup"] == 1
    assert api.calls["totals"] == 1
    assert data["test"]["heater_status_flow"] == 5.8
    assert data["test"]["heater_setup_powerMax"] == 21.0
    assert data["test"]["number_of_watertaps"] == 5

    clock["now"] = 5.0
    data = await fetcher.fetch_states()
    assert api.calls["status"] == 2
    assert api.calls["setup"] == 1
    assert api.calls["totals"] == 1
    assert data["test"]["number_of_watertaps"] == 5

    clock["now"] = 65.0
    await fetcher.fetch_states()
    assert api.calls["status"] == 3
    assert api.calls["setup"] == 1
    assert api.calls["totals"] == 2

    clock["now"] = 310.0
    await fetcher.fetch_states()
    assert api.calls["status"] == 4
    assert api.calls["setup"] == 2
    assert api.calls["totals"] == 3


async def test_polling_resets_cache_for_new_instance(monkeypatch):
    """Test that a new library instance triggers a full refresh."""
    clock = {"now": 0.0}
    monkeypatch.setattr(integration, "monotonic", lambda: clock["now"])

    fake_hass = FakeHass({"test": FakeClageHomeServer()})
    fetcher = integration.HomeserverStateFetcher(fake_hass)
    await fetcher.fetch_states()

    new_api = FakeClageHomeServer()
    fake_hass.data[DOMAIN]["api"]["test"] = new_api
    clock["now"] = 5.0
    await fetcher.fetch_states()

    assert new_api.calls["status"] == 1
    assert new_api.calls["setup"] == 1
    assert new_api.calls["totals"] == 1


async def test_polling_fails_when_live_status_is_missing(monkeypatch):
    """Test that missing live data raises UpdateFailed."""
    clock = {"now": 0.0}
    monkeypatch.setattr(integration, "monotonic", lambda: clock["now"])

    api = FakeClageHomeServer()
    api.status = {}
    fetcher = integration.HomeserverStateFetcher(FakeHass({"test": api}))

    with pytest.raises(UpdateFailed):
        await fetcher.fetch_states()


async def test_polling_keeps_cached_values(monkeypatch):
    """Test that failed setup and totals refreshes keep cached values."""
    clock = {"now": 0.0}
    monkeypatch.setattr(integration, "monotonic", lambda: clock["now"])

    api = FakeClageHomeServer()
    fetcher = integration.HomeserverStateFetcher(FakeHass({"test": api}))
    await fetcher.fetch_states()

    api.setup = {}
    api.totals = {}
    clock["now"] = 310.0
    data = await fetcher.fetch_states()

    assert data["test"]["heater_setup_powerMax"] == 21.0
    assert data["test"]["number_of_watertaps"] == 5
