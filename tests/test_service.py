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


async def test_additional_setting_services(hass, setup_entry, mock_clage):
    """Test the services for the other writable settings."""
    api = mock_clage.instances[-1]
    target = {
        "homeserver_name": ENTRY_DATA[CONF_NAME],
        "heater_id": ENTRY_DATA[CONF_HEATER_ID],
    }

    await hass.services.async_call(
        DOMAIN,
        "set_flow_limit",
        {**target, "value": "6.5"},
        blocking=True,
    )
    await hass.services.async_call(
        DOMAIN,
        "set_temperature_limit",
        {**target, "temperature": 55},
        blocking=True,
    )
    await hass.services.async_call(
        DOMAIN,
        "set_load_shedding",
        {**target, "enabled": True},
        blocking=True,
    )
    await hass.services.async_call(
        DOMAIN,
        "set_sound",
        {**target, "enabled": False},
        blocking=True,
    )
    await hass.async_block_till_done()

    assert api.last_flow_limit == "6.5"
    assert api.last_temperature_limit == 55
    assert api.last_load_shedding is True
    assert api.last_sound is False
