"""Tests for the CLAGE Homeserver sensor service."""

from custom_components.clage_homeserver.const import (
    CONF_HEATER_ID,
    CONF_NAME,
    DOMAIN,
)

from .fake_clage import ENTRY_DATA


async def test_set_temperature_service(hass, setup_entry, mock_clage):
    """Test the set_temperature service."""
    api = mock_clage.instances[-1]

    await hass.services.async_call(
        DOMAIN,
        "set_temperature",
        {
            "homeserver_name": ENTRY_DATA[CONF_NAME],
            "heater_id": ENTRY_DATA[CONF_HEATER_ID],
            "temperature": 45,
        },
        blocking=True,
    )
    await hass.async_block_till_done()

    assert api.last_temperature == 45
    assert api.calls["set_temperature"] == 1
