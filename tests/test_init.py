"""Test the basic setup of the CLAGE Homeserver integration."""

from homeassistant.config_entries import ConfigEntryState


async def test_setup_entry(hass, setup_entry):
    """Test that a config entry can be set up and unloaded."""
    assert setup_entry.state is ConfigEntryState.LOADED

    assert await hass.config_entries.async_unload(setup_entry.entry_id)
    assert setup_entry.state is ConfigEntryState.NOT_LOADED
