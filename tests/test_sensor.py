"""Tests for the CLAGE Homeserver sensors."""

import pytest
from homeassistant.helpers import entity_registry as er

from custom_components.clage_homeserver.const import CONF_NAME, DOMAIN

from .fake_clage import ENTRY_DATA


@pytest.mark.parametrize(
    ("attribute", "state_value", "unit", "device_class"),
    [
        ("heater_status_flow", "5.8", "L/min", "volume_flow_rate"),
        ("heater_status_flowMax", "AUTO", None, None),
        ("heater_status_power", "15.4", "kW", "power"),
        ("heater_status_powerMax", "21.0", "kW", "power"),
        ("heater_status_power100", "75.0", "%", None),
        ("heater_status_tLimit", "55.0", "°C", "temperature"),
        ("heater_setup_flowMax", "AUTO", None, None),
        ("heater_setup_loadShedding", "0.0", None, None),
        ("heater_setup_powerMax", "21.0", "kW", "power"),
        ("heater_setup_totalPowerConsumption", "323.76", "kWh", "energy"),
        ("heater_setup_totalWaterConsumption", "23329.0", "L", "water"),
        ("heater_setup_totalTappings", "14450", None, None),
    ],
)
async def test_sensor_state_and_units(
    hass, setup_entry, attribute, state_value, unit, device_class
):
    """Test selected sensor states, units and device classes."""
    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id(
        "sensor", DOMAIN, f"{ENTRY_DATA[CONF_NAME]}_{attribute}"
    )
    assert entity_id is not None

    state = hass.states.get(entity_id)
    assert state is not None
    assert state.state == state_value
    assert state.attributes.get("unit_of_measurement") == unit
    assert state.attributes.get("device_class") == device_class


async def test_timestamp_sensor(hass, setup_entry):
    """Test that the homeserver time is exposed as a valid timestamp."""
    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id(
        "sensor",
        DOMAIN,
        f"{ENTRY_DATA[CONF_NAME]}_homeserver_time",
    )
    assert entity_id is not None

    state = hass.states.get(entity_id)
    assert state is not None
    assert state.state == "2026-12-16T20:00:00+00:00"
    assert state.attributes.get("device_class") == "timestamp"


async def test_watertaps_sensor_is_not_total_increasing(hass, setup_entry):
    """Test that the available tap log count is not treated as a total."""
    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id(
        "sensor",
        DOMAIN,
        f"{ENTRY_DATA[CONF_NAME]}_number_of_watertaps",
    )
    assert entity_id is not None

    state = hass.states.get(entity_id)
    assert state is not None
    assert state.state == "5"
    assert state.attributes.get("state_class") is None


@pytest.mark.parametrize(
    "attribute",
    [
        "heater_setup_totalPowerConsumption",
        "heater_setup_totalWaterConsumption",
        "heater_setup_totalTappings",
    ],
)
async def test_native_lifetime_sensors_are_total_increasing(
    hass, setup_entry, attribute
):
    """Test that the device lifetime counters are total sensors."""
    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id(
        "sensor", DOMAIN, f"{ENTRY_DATA[CONF_NAME]}_{attribute}"
    )
    assert entity_id is not None

    state = hass.states.get(entity_id)
    assert state is not None
    assert state.attributes.get("state_class") == "total_increasing"
