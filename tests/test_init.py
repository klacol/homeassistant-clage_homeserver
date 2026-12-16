"""Test the basic setup of the CLAGE Homeserver integration."""

from homeassistant.config_entries import ConfigEntryState
from pytest_homeassistant.common import MockConfigEntry

from custom_components.clage_homeserver.const import CONF_NAME, DOMAIN

from .fake_clage import ENTRY_DATA


async def test_setup_entry(hass, setup_entry):
    """Test that a config entry can be set up and unloaded."""
    assert setup_entry.state is ConfigEntryState.LOADED

    assert await hass.config_entries.async_unload(setup_entry.entry_id)
    assert setup_entry.state is ConfigEntryState.NOT_LOADED


async def test_setup_entry_without_stored_name(hass, mock_clage):
    """Test setup of an entry whose data has no name key."""
    data = dict(ENTRY_DATA)
    del data[CONF_NAME]
    entry = MockConfigEntry(
        domain=DOMAIN,
        version=3,
        title="legacy_homeserver",
        data=data,
    )
    entry.add_to_hass(hass)

    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.LOADED
