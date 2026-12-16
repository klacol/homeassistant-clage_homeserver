"""Tests for CLAGE Homeserver config entry migration."""

from pytest_homeassistant.common import MockConfigEntry

from custom_components.clage_homeserver import async_migrate_entry
from custom_components.clage_homeserver.const import (
    CONF_HOMESERVER_IP_ADDRESS,
    CONF_NAME,
    CONF_PASSWORD,
    DOMAIN,
)


async def test_migrate_v1_adds_password(hass):
    """Test that a v1 entry gets the default password and version 2."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        version=1,
        data={
            CONF_NAME: "test_homeserver",
            CONF_HOMESERVER_IP_ADDRESS: "192.168.0.78",
        },
    )
    entry.add_to_hass(hass)

    assert await async_migrate_entry(hass, entry)

    assert entry.version == 2
    assert entry.data[CONF_PASSWORD] == "smart"
    assert "CONF_PASSWORD" not in entry.data
