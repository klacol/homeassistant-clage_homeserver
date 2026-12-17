"""Module for management the configuration while the setup of the integration"""
from __future__ import annotations
import logging

from typing import Any

import clage_homeserver
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import HomeAssistant, callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.util import slugify

from .const import (
    DOMAIN,
    CONF_HOMESERVER_IP_ADDRESS,
    CONF_HOMESERVER_ID,
    CONF_HEATER_ID,
    CONF_NAME,
    CONF_PASSWORD,
    CONF_WRITE_USERNAME,
    CONF_WRITE_PASSWORD,
)

_LOGGER = logging.getLogger(__name__)


@callback
def clage_homeserver_entries(hass: HomeAssistant):
    """Return the site_ids for the domain."""

    _LOGGER.debug("clage_homeserver_entries")
    return {
        (entry.data[CONF_HOMESERVER_IP_ADDRESS])
        for entry in hass.config_entries.async_entries(DOMAIN)
    }


class Clage_HomeserverConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Config flow for clage_homeserver setup."""

    VERSION = 3

    def __init__(self) -> None:
        """Initialize the config flow."""
        self._errors = {}

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        """Get the options flow for this handler."""
        return ClageHomeserverOptionsFlowHandler()

    def _ip_address_in_configuration_exists(self, ip_address: str) -> bool:
        """Return True if ip_address exists in configuration."""
        return ip_address in clage_homeserver_entries(self.hass)

    def _check_ip_address(
        self, ip_address: str, homeserver_id: str, heater_id: str, password: str,
    ) -> bool:
        """Check if we can connect to the soleredge api service."""
        api = clage_homeserver.ClageHomeServer(
            ipAddress=ip_address, homeserverId=homeserver_id, heaterId=heater_id, password=password
        )
        response = api.requestStatus()
        if not response:
            self._errors[CONF_HOMESERVER_IP_ADDRESS] = "could_not_connect"
            return False
        if response.get("homeserver_success") is not True:
            self._errors[CONF_HOMESERVER_IP_ADDRESS] = "homeserver_not_active"
            return False
        return True

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Step when user initializes a integration."""
        self._errors = {}
        if user_input is not None:
            name = slugify(user_input.get(CONF_NAME))
            if self._ip_address_in_configuration_exists(
                user_input[CONF_HOMESERVER_IP_ADDRESS]
            ):
                self._errors[CONF_HOMESERVER_IP_ADDRESS] = "already_configured"
            else:
                ip_address = user_input[CONF_HOMESERVER_IP_ADDRESS]
                homeserver_id = user_input[CONF_HOMESERVER_ID]
                heater_id = user_input[CONF_HEATER_ID]
                password = user_input[CONF_PASSWORD]
                write_username = user_input.get(CONF_WRITE_USERNAME, "")
                write_password = user_input.get(CONF_WRITE_PASSWORD, "")
                if bool(write_username) != bool(write_password):
                    self._errors[CONF_WRITE_USERNAME] = "write_credentials_incomplete"
                else:
                    can_connect = await self.hass.async_add_executor_job(
                        self._check_ip_address,
                        ip_address,
                        homeserver_id,
                        heater_id,
                        password,
                    )
                    if can_connect:
                        return self.async_create_entry(
                            title=name,
                            data={
                                CONF_NAME: name,
                                CONF_HOMESERVER_IP_ADDRESS: ip_address,
                                CONF_HOMESERVER_ID: homeserver_id,
                                CONF_HEATER_ID: heater_id,
                                CONF_PASSWORD: password,
                                CONF_WRITE_USERNAME: write_username,
                                CONF_WRITE_PASSWORD: write_password,
                            },
                        )

        else:
            user_input = {
                CONF_NAME: "",
                CONF_HOMESERVER_IP_ADDRESS: "",
                CONF_HOMESERVER_ID: "",
                CONF_HEATER_ID: "",
                CONF_PASSWORD: "",
                CONF_WRITE_USERNAME: "",
                CONF_WRITE_PASSWORD: "",
            }
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_NAME, default=user_input.get(CONF_NAME)): str,
                    vol.Required(
                        CONF_HOMESERVER_IP_ADDRESS,
                        default=user_input[CONF_HOMESERVER_IP_ADDRESS],
                    ): str,
                    vol.Required(
                        CONF_HOMESERVER_ID, default=user_input[CONF_HOMESERVER_ID]
                    ): str,
                    vol.Required(
                        CONF_HEATER_ID, default=user_input[CONF_HEATER_ID]
                    ): str,
                    vol.Required(
                        CONF_PASSWORD, default=user_input[CONF_PASSWORD]
                    ): str,
                    vol.Optional(
                        CONF_WRITE_USERNAME,
                        default=user_input.get(CONF_WRITE_USERNAME, ""),
                    ): str,
                    vol.Optional(
                        CONF_WRITE_PASSWORD,
                        default=user_input.get(CONF_WRITE_PASSWORD, ""),
                    ): str,
                }
            ),
            errors=self._errors,
        )


class ClageHomeserverOptionsFlowHandler(config_entries.OptionsFlow):
    """Handle options flow for CLAGE Homeserver."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Manage the options."""
        errors = {}

        if user_input is not None:
            write_username = user_input.get(CONF_WRITE_USERNAME, "")
            write_password = user_input.get(CONF_WRITE_PASSWORD, "")
            if bool(write_username) != bool(write_password):
                errors[CONF_WRITE_USERNAME] = "write_credentials_incomplete"
            else:
                # Update the config entry data with new values
                new_data = {**self.config_entry.data, **user_input}
                self.hass.config_entries.async_update_entry(
                    self.config_entry, data=new_data
                )
                return self.async_create_entry(title="", data={})

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_HOMESERVER_IP_ADDRESS,
                        default=self.config_entry.data.get(CONF_HOMESERVER_IP_ADDRESS, ""),
                    ): str,
                    vol.Required(
                        CONF_HOMESERVER_ID,
                        default=self.config_entry.data.get(CONF_HOMESERVER_ID, ""),
                    ): str,
                    vol.Required(
                        CONF_HEATER_ID,
                        default=self.config_entry.data.get(CONF_HEATER_ID, ""),
                    ): str,
                    vol.Required(
                        CONF_PASSWORD,
                        default=self.config_entry.data.get(CONF_PASSWORD, ""),
                    ): str,
                    vol.Optional(
                        CONF_WRITE_USERNAME,
                        default=self.config_entry.data.get(CONF_WRITE_USERNAME, ""),
                    ): str,
                    vol.Optional(
                        CONF_WRITE_PASSWORD,
                        default=self.config_entry.data.get(CONF_WRITE_PASSWORD, ""),
                    ): str,
                }
            ),
            errors=errors,
        )
