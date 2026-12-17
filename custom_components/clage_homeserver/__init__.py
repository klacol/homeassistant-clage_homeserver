"""clage_homeserver integration"""
import voluptuous as vol
import ipaddress
import logging
from datetime import timedelta
from time import monotonic
import homeassistant.helpers.config_validation as cv
from homeassistant.const import CONF_SCAN_INTERVAL
from homeassistant.core import HomeAssistant, valid_entity_id
from homeassistant.config_entries import ConfigEntry
from homeassistant import core
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.discovery import async_load_platform
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import (
    DOMAIN,
    CONF_NAME,
    CONF_HOMESERVERS,
    CONF_HOMESERVER_IP_ADDRESS,
    CONF_HOMESERVER_ID,
    CONF_HEATER_ID,
    CONF_PASSWORD,
    CONF_WRITE_USERNAME,
    CONF_WRITE_PASSWORD,
    HOMESERVER_API,
)

from clage_homeserver import ClageHomeServer

_LOGGER = logging.getLogger(__name__)

SERVICE_HOMESERVE_NAME_ATTRIBUTE = "homeserver_name"
SERVICE_HEATER_ID_ATTRIBUTE = "heater_id"
SERVICE_HEATER_TEMPERATURE = "temperature"
SERVICE_VALUE_ATTRIBUTE = "value"
SERVICE_ENABLED_ATTRIBUTE = "enabled"


def _coerce_bool(value):
    """Convert a service value to a boolean."""
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in ("true", "1", "yes", "on")
    return bool(value)

MIN_UPDATE_INTERVAL = timedelta(seconds=5)
DEFAULT_UPDATE_INTERVAL = timedelta(seconds=5)

SETUP_UPDATE_INTERVAL = 300
TOTALS_UPDATE_INTERVAL = 60

CONFIG_SCHEMA = vol.Schema(
    {
        DOMAIN: vol.Schema(
            {
                vol.Optional(CONF_HOMESERVERS, default=[]): vol.All(
                    [
                        cv.ensure_list,
                        [
                            vol.All(
                                {
                                    vol.Required(CONF_NAME): vol.All(cv.string),
                                    vol.Required(CONF_HOMESERVER_IP_ADDRESS): vol.All(
                                        ipaddress.ip_address, cv.string
                                    ),
                                    vol.Required(CONF_HOMESERVER_ID): vol.All(
                                        cv.string
                                    ),
                                    vol.Required(CONF_HEATER_ID): vol.All(cv.string),
                                    vol.Required(CONF_PASSWORD): vol.All(cv.string),
                                    vol.Optional(CONF_WRITE_USERNAME, default=""): vol.All(cv.string),
                                    vol.Optional(CONF_WRITE_PASSWORD, default=""): vol.All(cv.string),
                                }
                            )
                        ],
                    ]
                ),
                vol.Optional(
                    CONF_SCAN_INTERVAL, default=DEFAULT_UPDATE_INTERVAL
                ): vol.All(cv.time_period, vol.Clamp(min=MIN_UPDATE_INTERVAL)),
            }
        )
    },
    extra=vol.ALLOW_EXTRA,
)


async def async_setup_entry(hass, config):
    """Setup the integration in HOME ASSISTANT (Read and apply the configuration)"""

    _LOGGER.info("Async_Setup_entry for clage_homeserver component")

    name = config.data.get(CONF_NAME) or config.title
    clage_homeserver = ClageHomeServer(
        config.data[CONF_HOMESERVER_IP_ADDRESS],
        config.data[CONF_HOMESERVER_ID],
        config.data[CONF_HEATER_ID],
        config.data[CONF_PASSWORD],
        writeUsername=config.data.get(CONF_WRITE_USERNAME) or None,
        writePassword=config.data.get(CONF_WRITE_PASSWORD) or None,
    )
    hass.data[DOMAIN]["api"][name] = clage_homeserver

    await hass.data[DOMAIN]["coordinator"].async_refresh()

    # device_registry = dr.async_get(hass)

    # device_registry.async_get_or_create(
    #     config_entry_id=config.entry_id,
    #     identifiers=f"{name}.{config.data[CONF_HOMESERVER_ID]}.{config.data[CONF_HEATER_ID]}",
    #     manufacturer="CLAGE GmbH",
    #     name=name,
    #     model="DSX Touch",
    #     configuration_url=config.data[CONF_HOMESERVER_IP_ADDRESS],
    # )

    config.async_on_unload(config.add_update_listener(update_listener))
    await hass.config_entries.async_forward_entry_setups(config, ["sensor"])
    return True


async def update_listener(hass, entry):
    """Handle options update."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass, entry):
    """Unload the integration clage_homeserver from HOME ASSISTANT"""

    name = entry.data.get(CONF_NAME) or entry.title
    _LOGGER.info("Unloading homeserver %s", name)
    unload_ok = await hass.config_entries.async_unload_platforms(entry, ["sensor"])
    if unload_ok:
        hass.data[DOMAIN]["api"].pop(name, None)
    return unload_ok

async def async_migrate_entry(hass: HomeAssistant, config_entry: ConfigEntry) -> bool:
    """Migrate old config entry."""
    data = dict(config_entry.data)
    version = config_entry.version

    if version == 1:
        data.setdefault(CONF_PASSWORD, "smart")
        version = 2

    if version == 2:
        if CONF_NAME not in data:
            data[CONF_NAME] = config_entry.title
        version = 3

    hass.config_entries.async_update_entry(config_entry, data=data, version=version)
    
    return True

class HomeserverStateFetcher:
    """Fetch live, setup and consumption data independently."""

    def __init__(self, hass):
        self._hass = hass
        self._cache = {}
        self._last_setup = {}
        self._last_totals = {}
        self._instances = {}

    def _forget_removed_homeservers(self, homeservers):
        """Drop cached data of homeservers that are no longer configured."""
        for name in list(self._cache):
            if name not in homeservers:
                self._cache.pop(name, None)
                self._last_setup.pop(name, None)
                self._last_totals.pop(name, None)
                self._instances.pop(name, None)

    def _reset_if_instance_changed(self, name, homeserver):
        """Reset cached data when the API instance was recreated."""
        if self._instances.get(name) is homeserver:
            return
        self._cache[name] = {}
        self._last_setup.pop(name, None)
        self._last_totals.pop(name, None)
        self._instances[name] = homeserver

    def invalidate_setup(self, name=None):
        """Force the next fetch to request setup data again."""
        if name is None:
            self._last_setup.clear()
        else:
            self._last_setup.pop(name, None)

    async def fetch_states(self):
        """Fetch the states from all configured homeservers."""
        homeservers = self._hass.data[DOMAIN]["api"]
        data = {}
        now = monotonic()

        self._forget_removed_homeservers(homeservers)

        for name, homeserver in homeservers.items():
            self._reset_if_instance_changed(name, homeserver)
            cached = self._cache[name]

            live_data = await self._hass.async_add_executor_job(
                homeserver.requestStatus
            )
            if not live_data:
                raise UpdateFailed(f"CLAGE live data unavailable for '{name}'")
            cached.update(live_data)

            if (
                name not in self._last_setup
                or now - self._last_setup[name] >= SETUP_UPDATE_INTERVAL
            ):
                self._last_setup[name] = now
                setup_data = await self._hass.async_add_executor_job(
                    homeserver.requestSetup
                )
                if setup_data:
                    cached.update(setup_data)
                else:
                    _LOGGER.warning(
                        "CLAGE setup data unavailable for '%s', keeping cached values",
                        name,
                    )

            if (
                name not in self._last_totals
                or now - self._last_totals[name] >= TOTALS_UPDATE_INTERVAL
            ):
                self._last_totals[name] = now
                totals = await self._hass.async_add_executor_job(
                    homeserver.GetConsumptionTotals
                )
                if totals:
                    cached.update(totals)
                else:
                    _LOGGER.warning(
                        "CLAGE consumption data unavailable for '%s', keeping cached values",
                        name,
                    )

            data[name] = dict(cached)

        return data


async def async_setup(hass: core.HomeAssistant, config: dict) -> bool:
    """Set up clage_homeserver platforms and services."""

    _LOGGER.debug("clage_homeserver: async_setup")
    scan_interval = DEFAULT_UPDATE_INTERVAL

    hass.data[DOMAIN] = {}
    homeserver_api = {}
    homeservers = []
    if DOMAIN in config:
        scan_interval = config[DOMAIN].get(CONF_SCAN_INTERVAL, DEFAULT_UPDATE_INTERVAL)

        homeservers = config[DOMAIN].get(CONF_HOMESERVERS, [])

        for homeserver in homeservers:
            homeserver_name = homeserver[0][CONF_NAME]
            ip_address = homeserver[0][CONF_HOMESERVER_IP_ADDRESS]
            homeserver_id = homeserver[0][CONF_HOMESERVER_ID]
            heater_id = homeserver[0][CONF_HEATER_ID]
            password = homeserver[0][CONF_PASSWORD]
            write_username = homeserver[0].get(CONF_WRITE_USERNAME, "")
            write_password = homeserver[0].get(CONF_WRITE_PASSWORD, "")
            _LOGGER.info(
                "Setup: ip_address: '%s', homeserver_id: '%s', heater_id: '%s'",
                ip_address,
                homeserver_id,
                heater_id,
            )
            clage_home_server = ClageHomeServer(
                ip_address,
                homeserver_id,
                heater_id,
                password,
                writeUsername=write_username or None,
                writePassword=write_password or None,
            )
            homeserver_api[homeserver_name] = clage_home_server

    hass.data[DOMAIN]["api"] = homeserver_api

    homeserver_state_fetcher = HomeserverStateFetcher(hass)
    hass.data[DOMAIN]["fetcher"] = homeserver_state_fetcher

    coordinator = DataUpdateCoordinator(
        hass,
        _LOGGER,
        name=DOMAIN,
        update_method=homeserver_state_fetcher.fetch_states,
        update_interval=scan_interval,
    )
    homeserver_state_fetcher.coordinator = coordinator

    hass.data[DOMAIN]["coordinator"] = coordinator

    await coordinator.async_refresh()

    def _find_homeserver(call):
        """Find the homeserver targeted by a service call."""
        homeserver_name_input = call.data.get(SERVICE_HOMESERVE_NAME_ATTRIBUTE, "")
        heater_id_input = call.data.get(SERVICE_HEATER_ID_ATTRIBUTE, "")
        homeservers = hass.data[DOMAIN]["api"]
        if homeserver_name_input in homeservers:
            return (
                homeservers[homeserver_name_input],
                homeserver_name_input,
                homeserver_name_input,
                heater_id_input,
            )
        lowered_name = homeserver_name_input.lower()
        if lowered_name in homeservers:
            return (
                homeservers[lowered_name],
                lowered_name,
                homeserver_name_input,
                heater_id_input,
            )
        for name, api in homeservers.items():
            if (
                api.homeserverId == homeserver_name_input
                or api.heaterId == heater_id_input
            ):
                return api, name, homeserver_name_input, heater_id_input
        return None, None, homeserver_name_input, heater_id_input

    async def _call_setter(call, method_name, value):
        """Call a library setter and refresh the coordinator."""
        homeserver, homeserver_key, homeserver_name_input, heater_id_input = (
            _find_homeserver(call)
        )
        if homeserver is None:
            raise HomeAssistantError(
                f"Homeserver '{homeserver_name_input}' / heater "
                f"'{heater_id_input}' not found"
            )
        try:
            result = await hass.async_add_executor_job(
                getattr(homeserver, method_name), value
            )
        except Exception as ex:
            raise HomeAssistantError(f"Failed to call {method_name}: {ex}") from ex
        if not result:
            raise HomeAssistantError(f"Failed to call {method_name}")
        fetcher = hass.data[DOMAIN].get("fetcher")
        if fetcher is not None:
            fetcher.invalidate_setup(homeserver_key)
        await hass.data[DOMAIN]["coordinator"].async_refresh()

    async def async_handle_set_temperature(call):
        """Handle the service call to set the temperature of the heater."""
        _LOGGER.info("set_temperature service called with data: %s", dict(call.data))
        temperature_input = call.data.get(SERVICE_HEATER_TEMPERATURE, "")
        temperature = 0
        if isinstance(temperature_input, str):
            if temperature_input.isnumeric():
                temperature = int(temperature_input)
            elif valid_entity_id(temperature_input):
                state = hass.states.get(temperature_input)
                if state is None:
                    raise HomeAssistantError(
                        f"No state found for '{temperature_input}'"
                    )
                temperature = int(state.state)
            else:
                raise HomeAssistantError(
                    f"No valid value for '{SERVICE_HEATER_TEMPERATURE}': "
                    f"{temperature_input}"
                )
        else:
            temperature = temperature_input

        temperature = min(max(temperature, 20), 60)
        await _call_setter(call, "setTemperature", temperature)

    async def async_handle_set_flow_limit(call):
        """Handle the service call to set the flow limit."""
        value = call.data.get(SERVICE_VALUE_ATTRIBUTE)
        if value is None:
            raise HomeAssistantError("Missing 'value' for set_flow_limit")
        await _call_setter(call, "setFlowMax", value)

    async def async_handle_set_temperature_limit(call):
        """Handle the service call to set the temperature limit."""
        value = call.data.get(SERVICE_HEATER_TEMPERATURE)
        if value is None:
            raise HomeAssistantError(
                "Missing 'temperature' for set_temperature_limit"
            )
        await _call_setter(call, "setScaldProtection", value)

    async def async_handle_set_load_shedding(call):
        """Handle the service call to enable or disable load shedding."""
        value = call.data.get(SERVICE_ENABLED_ATTRIBUTE)
        if value is None:
            raise HomeAssistantError("Missing 'enabled' for set_load_shedding")
        await _call_setter(call, "setLoadShedding", _coerce_bool(value))

    async def async_handle_set_sound(call):
        """Handle the service call to enable or disable the sound."""
        value = call.data.get(SERVICE_ENABLED_ATTRIBUTE)
        if value is None:
            raise HomeAssistantError("Missing 'enabled' for set_sound")
        await _call_setter(call, "setSound", _coerce_bool(value))

    hass.services.async_register(
        DOMAIN, "set_temperature", async_handle_set_temperature
    )
    hass.services.async_register(DOMAIN, "set_flow_limit", async_handle_set_flow_limit)
    hass.services.async_register(
        DOMAIN, "set_temperature_limit", async_handle_set_temperature_limit
    )
    hass.services.async_register(
        DOMAIN, "set_load_shedding", async_handle_set_load_shedding
    )
    hass.services.async_register(DOMAIN, "set_sound", async_handle_set_sound)

    hass.async_create_task(
        async_load_platform(
            hass,
            "sensor",
            DOMAIN,
            {CONF_HOMESERVERS: homeservers, HOMESERVER_API: homeserver_api},
            config,
        )
    )

    return True
