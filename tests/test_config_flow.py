"""Tests for the CLAGE Homeserver config and options flows."""

from homeassistant import config_entries
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant.common import MockConfigEntry

from custom_components.clage_homeserver.const import (
    CONF_HEATER_ID,
    CONF_HOMESERVER_ID,
    CONF_HOMESERVER_IP_ADDRESS,
    CONF_NAME,
    CONF_PASSWORD,
    CONF_WRITE_USERNAME,
    CONF_WRITE_PASSWORD,
    DOMAIN,
)

from .fake_clage import ENTRY_DATA


async def _start_user_flow(hass):
    return await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )


async def test_user_flow_creates_entry(hass, mock_clage):
    """Test a successful user configuration flow."""
    result = await _start_user_flow(hass)
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "user"

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], user_input=dict(ENTRY_DATA)
    )
    await hass.async_block_till_done()

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == ENTRY_DATA[CONF_NAME]
    assert result["data"] == ENTRY_DATA


async def test_user_flow_rejects_duplicate_ip(hass, mock_clage):
    """Test that an already configured IP address is rejected."""
    MockConfigEntry(domain=DOMAIN, data=dict(ENTRY_DATA)).add_to_hass(hass)

    result = await _start_user_flow(hass)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], user_input=dict(ENTRY_DATA)
    )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {
        CONF_HOMESERVER_IP_ADDRESS: "already_configured"
    }


async def test_user_flow_creates_entry_with_write_credentials(hass, mock_clage):
    """Test that optional write credentials are stored in the entry."""
    result = await _start_user_flow(hass)
    user_input = {
        **ENTRY_DATA,
        CONF_WRITE_USERNAME: "appadmin",
        CONF_WRITE_PASSWORD: "admin-password",
    }
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], user_input=user_input
    )
    await hass.async_block_till_done()

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["data"][CONF_WRITE_USERNAME] == "appadmin"
    assert result["data"][CONF_WRITE_PASSWORD] == "admin-password"


async def test_user_flow_rejects_incomplete_write_credentials(hass, mock_clage):
    """Test that a write username without a password is rejected."""
    result = await _start_user_flow(hass)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        user_input={
            **ENTRY_DATA,
            CONF_WRITE_USERNAME: "appadmin",
            CONF_WRITE_PASSWORD: "",
        },
    )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {
        CONF_WRITE_USERNAME: "write_credentials_incomplete"
    }


async def test_user_flow_rejects_missing_response(hass, mock_clage, monkeypatch):
    """Test that an empty status response is reported as connection failure."""
    monkeypatch.setattr(mock_clage, "requestStatus", lambda self: {})

    result = await _start_user_flow(hass)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], user_input=dict(ENTRY_DATA)
    )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {CONF_HOMESERVER_IP_ADDRESS: "could_not_connect"}


async def test_user_flow_rejects_inactive_homeserver(
    hass, mock_clage, monkeypatch
):
    """Test that an unsuccessful API response is reported correctly."""
    monkeypatch.setattr(
        mock_clage, "requestStatus", lambda self: {"homeserver_success": False}
    )

    result = await _start_user_flow(hass)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], user_input=dict(ENTRY_DATA)
    )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {CONF_HOMESERVER_IP_ADDRESS: "homeserver_not_active"}


async def test_options_flow_updates_entry(hass, mock_clage):
    """Test that the options flow updates the config entry data."""
    entry = MockConfigEntry(domain=DOMAIN, data=dict(ENTRY_DATA))
    entry.add_to_hass(hass)

    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "init"

    new_data = {
        CONF_HOMESERVER_IP_ADDRESS: "192.168.0.99",
        CONF_HOMESERVER_ID: "F8F005DB0CD8",
        CONF_HEATER_ID: "2016FFEE23",
        CONF_PASSWORD: "secret",
        CONF_WRITE_USERNAME: "appadmin",
        CONF_WRITE_PASSWORD: "admin-password",
    }
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input=new_data
    )

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.data[CONF_NAME] == ENTRY_DATA[CONF_NAME]
    assert entry.data[CONF_HOMESERVER_IP_ADDRESS] == "192.168.0.99"
    assert entry.data[CONF_HOMESERVER_ID] == "F8F005DB0CD8"
    assert entry.data[CONF_HEATER_ID] == "2016FFEE23"
    assert entry.data[CONF_PASSWORD] == "secret"
    assert entry.data[CONF_WRITE_USERNAME] == "appadmin"
    assert entry.data[CONF_WRITE_PASSWORD] == "admin-password"


async def test_options_flow_rejects_incomplete_write_credentials(
    hass, mock_clage
):
    """Test that the options flow validates the write credential pair."""
    entry = MockConfigEntry(domain=DOMAIN, data=dict(ENTRY_DATA))
    entry.add_to_hass(hass)

    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        user_input={
            CONF_HOMESERVER_IP_ADDRESS: ENTRY_DATA[CONF_HOMESERVER_IP_ADDRESS],
            CONF_HOMESERVER_ID: ENTRY_DATA[CONF_HOMESERVER_ID],
            CONF_HEATER_ID: ENTRY_DATA[CONF_HEATER_ID],
            CONF_PASSWORD: ENTRY_DATA[CONF_PASSWORD],
            CONF_WRITE_USERNAME: "appadmin",
            CONF_WRITE_PASSWORD: "",
        },
    )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {
        CONF_WRITE_USERNAME: "write_credentials_incomplete"
    }
