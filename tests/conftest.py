"""Shared test fixtures for the CLAGE Homeserver integration."""

import pytest
from pytest_homeassistant.common import MockConfigEntry

from custom_components.clage_homeserver.const import DOMAIN

from .fake_clage import ENTRY_DATA, FakeClageHomeServer


@pytest.fixture
def mock_clage(monkeypatch):
    """Replace the CLAGE client with a fake implementation."""
    import custom_components.clage_homeserver as integration

    FakeClageHomeServer.instances.clear()
    monkeypatch.setattr(integration, "ClageHomeServer", FakeClageHomeServer)
    monkeypatch.setattr("clage_homeserver.ClageHomeServer", FakeClageHomeServer)
    return FakeClageHomeServer


@pytest.fixture
async def setup_entry(hass, mock_clage):
    """Set up the integration with a fake CLAGE client."""
    entry = MockConfigEntry(domain=DOMAIN, data=dict(ENTRY_DATA))
    entry.add_to_hass(hass)

    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry
