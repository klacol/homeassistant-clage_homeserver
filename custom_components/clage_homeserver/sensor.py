"""Platform for clage_homeserver sensor integration."""
from datetime import datetime
import logging
from .sensor_definition import SensorDefinition
from homeassistant import core, config_entries
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.components.sensor import (
    SensorStateClass,
    SensorEntity,
)

from homeassistant.const import (
    CURRENCY_CENT,
    UnitOfEnergy,
    PERCENTAGE,
    UnitOfTemperature,
    UnitOfTime,
    UnitOfVolumeFlowRate,
    SIGNAL_STRENGTH_DECIBELS_MILLIWATT,
    UnitOfVolume,
)

from homeassistant.components.sensor import (
    SensorDeviceClass,
)

from homeassistant.helpers.entity import EntityCategory

from .const import (
    DOMAIN,
    CONF_HOMESERVERS,
    CONF_NAME,
    CONF_HOMESERVER_IP_ADDRESS,
    CONF_HOMESERVER_ID,
    CONF_HEATER_ID,
)

AMPERE = "A"
VOLT = "V"
POWER_KILO_WATT = "kW"
PERCENT = "%"

_LOGGER = logging.getLogger(__name__)

_sensors = [
    SensorDefinition(
        system_name="homeserver_version",
        name="Homeserver Version",
        definition="Version der Software und des API des Homeservers",
        unit=None,
        state_class=None,
        device_class=None,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorDefinition(
        system_name="homeserver_error",
        name="Fehlerstatus",
        definition="Fehlerstatus beim Abfragen des Homeservers",
        unit=None,
        state_class=None,
        device_class=None,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorDefinition(
        system_name="homeserver_time",
        name="Uhrzeit (UTC)",
        definition="Uhrzeit des Homeservers in der UTC-Zeitzone (+00:00 Greenwich)",
        unit=None,
        state_class=None,
        device_class=SensorDeviceClass.TIMESTAMP,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorDefinition(
        system_name="homeserver_success",
        name="Erfolgsstatus API",
        definition="",
        unit=None,
        state_class=None,
        device_class=None,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorDefinition(
        system_name="heater_id",
        name="Durchlauferhitzer ID",
        definition="Individuelle ID des Durchlauferhitzers (z.B. CLAGE DSX Touch), so wie in der CLAGE Smart Control App angezeigt",
        unit=None,
        state_class=None,
        device_class=None,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorDefinition(
        system_name="heater_busId",
        name="Bus ID",
        definition="Adresse des Durchlauferhitzers auf dem Bus",
        unit=None,
        state_class=None,
        device_class=None,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorDefinition(
        system_name="heater_name",
        name="Name",
        definition="Individueller Name des Durchlauferhitzers, der bei der Konfiguration vergeben wurde, z.B. 'Warmwasser Bad oben'",
        unit=None,
        state_class=None,
        device_class=None,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorDefinition(
        system_name="heater_connected",
        name="Verbindungsstatus",
        definition="",
        unit=None,
        state_class=None,
        device_class=None,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorDefinition(
        system_name="heater_signal",
        name="Signalstatus",
        definition="",
        unit=None,
        state_class=None,
        device_class=None,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorDefinition(
        system_name="heater_rssi",
        name="Funksignalstärke",
        definition="Funksignalstärke des Gerätes am Server (größer => besser)",
        unit=SIGNAL_STRENGTH_DECIBELS_MILLIWATT,
        state_class=SensorStateClass.MEASUREMENT,
        device_class=SensorDeviceClass.SIGNAL_STRENGTH,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorDefinition(
        system_name="heater_lqi",
        name="Verbindungsqualität",
        definition="Zahlenwert als Indikator für Verbindungsqualität (kleiner => besser)",
        unit=None,
        state_class=SensorStateClass.MEASUREMENT,
        device_class=None,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorDefinition(
        system_name="heater_status_setpoint",
        name="Soll-Auslauftemperatur",
        definition="",
        unit=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        device_class=SensorDeviceClass.TEMPERATURE,
        entity_category=None,
    ),
    SensorDefinition(
        system_name="heater_status_tLimit",
        name="Temperaturlimit",
        definition="Maximale Auslauftemperatur; 0 = aus",
        unit=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        device_class=SensorDeviceClass.TEMPERATURE,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorDefinition(
        system_name="heater_status_tIn",
        name="Einlauftemperatur",
        definition="Temperatur des kalten Wassers, das in den Durchlauferhitzer reinfließt",
        unit=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        device_class=SensorDeviceClass.TEMPERATURE,
        entity_category=None,
    ),
    SensorDefinition(
        system_name="heater_status_tOut",
        name="Auslauftemperatur",
        definition="Temperatur des warmen Wassers, das aus dem Durchlauferhitzer rausfließt",
        unit=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        device_class=SensorDeviceClass.TEMPERATURE,
        entity_category=None,
    ),
    SensorDefinition(
        system_name="heater_status_tP1",
        name="Temperaturspeicher 1",
        definition="Speicherplatz 1 für individuelle Temperatureinstellungen",
        unit=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        device_class=SensorDeviceClass.TEMPERATURE,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorDefinition(
        system_name="heater_status_tP2",
        name="Temperaturspeicher 2",
        definition="Speicherplatz 2 für individuelle Temperatureinstellungen",
        unit=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        device_class=SensorDeviceClass.TEMPERATURE,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorDefinition(
        system_name="heater_status_tP3",
        name="Temperaturspeicher 3",
        definition="Speicherplatz 3 für individuelle Temperatureinstellungen",
        unit=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        device_class=SensorDeviceClass.TEMPERATURE,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorDefinition(
        system_name="heater_status_tP4",
        name="Temperaturspeicher 4",
        definition="Speicherplatz 4 für individuelle Temperatureinstellungen",
        unit=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        device_class=SensorDeviceClass.TEMPERATURE,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorDefinition(
        system_name="heater_status_flow",
        name="Aktuelle Durchflussmenge",
        definition="",
        unit=UnitOfVolumeFlowRate.LITERS_PER_MINUTE,
        state_class=SensorStateClass.MEASUREMENT,
        device_class=SensorDeviceClass.VOLUME_FLOW_RATE,
        entity_category=None,
    ),
    SensorDefinition(
        system_name="heater_status_flowMax",
        name="Maximale Durchflussmenge",
        definition="",
        unit=None,
        state_class=None,
        device_class=None,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorDefinition(
        system_name="heater_status_valvePos",
        name="Ventilposition",
        definition="Stellposition des elektrischen Ventils (0 = Zu, 100 = Offen)",
        unit=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        device_class=None,
        entity_category=None,
    ),
    SensorDefinition(
        system_name="heater_status_valveFlags",
        name="Einstellung Ventil",
        definition="",
        unit=None,
        state_class=None,
        device_class=None,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorDefinition(
        system_name="heater_status_power",
        name="Leistungsaufnahme",
        definition="Aktuelle Leistungsaufnahme des Durchlauferhitzers",
        unit=POWER_KILO_WATT,
        state_class=SensorStateClass.MEASUREMENT,
        device_class=SensorDeviceClass.POWER,
        entity_category=None,
    ),
    SensorDefinition(
        system_name="heater_status_powerMax",
        name="Leistungsaufnahme max.",
        definition="Nennleistung des Durchlauferhitzers",
        unit=POWER_KILO_WATT,
        state_class=SensorStateClass.MEASUREMENT,
        device_class=SensorDeviceClass.POWER,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorDefinition(
        system_name="heater_status_power100",
        name="Leistungsauslastung",
        definition="Prozentuale Leistungsauslastung",
        unit=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        device_class=None,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorDefinition(
        system_name="heater_status_error",
        name="Fehlerstatus",
        definition="",
        unit=None,
        state_class=None,
        device_class=None,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorDefinition(
        system_name="heater_setup_swVersion",
        name="Softwareversion",
        definition="Version der Gerätesoftware",
        unit=None,
        state_class=None,
        device_class=None,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorDefinition(
        system_name="heater_setup_serialDevice",
        name="Geräteseriennummer",
        definition="Seriennummer des Gerätes",
        unit=None,
        state_class=None,
        device_class=None,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorDefinition(
        system_name="heater_setup_serialPowerUnit",
        name="Leistungsteilsseriennummer",
        definition="Seriennummer des Leistungsteils",
        unit=None,
        state_class=None,
        device_class=None,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorDefinition(
        system_name="heater_setup_flowMax",
        name="Durchflussmengenbegrenzung (Liter/Minute)",
        definition="Durchflussmengenbegrenzung 0/255=aus, 253=ECO,254=AUTO",
        unit=None,
        state_class=None,
        device_class=None,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorDefinition(
        system_name="heater_setup_loadShedding",
        name="Lastabwurf",
        definition="Durchflussmengenbegrenzung 0/255=aus, 253=ECO,254=AUTO",
        unit=None,
        state_class=None,
        device_class=None,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorDefinition(
        system_name="heater_setup_scaldProtection",
        name="Verbrühschutztemperatur",
        definition="Schutztemperatur; 0=aus; entspr. tLimit",
        unit=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        device_class=SensorDeviceClass.TEMPERATURE,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorDefinition(
        system_name="heater_setup_sound",
        name="Signalton",
        definition="Signalton bei Fehlern",
        unit=None,
        state_class=None,
        device_class=None,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorDefinition(
        system_name="heater_setup_fcpAddr",
        name="Adresse",
        definition="Interne Busadresse",
        unit=None,
        state_class=None,
        device_class=None,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorDefinition(
        system_name="heater_setup_powerCosts",
        name="Kosten pro kWh (Cent)",
        definition="Interne Busadresse",
        unit=CURRENCY_CENT,
        state_class=SensorStateClass.MEASUREMENT,
        device_class=None,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorDefinition(
        system_name="heater_setup_powerMax",
        name="Leistungsaufnahme (max.)",
        definition="Nennleistung des Durchlauferhitzers",
        unit=POWER_KILO_WATT,
        state_class=SensorStateClass.MEASUREMENT,
        device_class=SensorDeviceClass.POWER,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorDefinition(
        system_name="heater_setup_calValue",
        name="Interner Kontrollwert",
        definition="",
        unit=None,
        state_class=None,
        device_class=None,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    SensorDefinition(
        system_name="heater_setup_timerPowerOn",
        name="Heizdauer",
        definition="",
        unit=UnitOfTime.MINUTES,
        state_class=SensorStateClass.MEASUREMENT,
        device_class=None,
        entity_category=None,
    ),
    SensorDefinition(
        system_name="heater_setup_timerLifetime",
        name="Gesamt-Betriebsdauer",
        definition="",
        unit=UnitOfTime.HOURS,
        state_class=SensorStateClass.TOTAL_INCREASING,
        device_class=SensorDeviceClass.DURATION,
        entity_category=None,
    ),
    SensorDefinition(
        system_name="heater_setup_timerStandby",
        name="Betriebsdauer seit dem letzten Stromausfall",
        definition="",
        unit=UnitOfTime.HOURS,
        state_class=SensorStateClass.TOTAL_INCREASING,
        device_class=SensorDeviceClass.DURATION,
        entity_category=None,
    ),
    SensorDefinition(
        system_name="heater_setup_totalPowerConsumption",
        name="Gesamt-Energieverbrauch (Gerät)",
        definition="Vom Durchlauferhitzer gemeldeter Gesamtenergiezähler seit Inbetriebnahme",
        unit=UnitOfEnergy.KILO_WATT_HOUR,
        state_class=SensorStateClass.TOTAL_INCREASING,
        device_class=SensorDeviceClass.ENERGY,
        entity_category=None,
    ),
    SensorDefinition(
        system_name="heater_setup_totalWaterConsumption",
        name="Gesamt-Wasserverbrauch (Gerät)",
        definition="Vom Durchlauferhitzer gemeldeter Gesamtwasserzähler seit Inbetriebnahme; bei älterer Firmware ggf. unzuverlässig",
        unit=UnitOfVolume.LITERS,
        state_class=SensorStateClass.TOTAL_INCREASING,
        device_class=SensorDeviceClass.WATER,
        entity_category=None,
    ),
    SensorDefinition(
        system_name="heater_setup_totalTappings",
        name="Zapfungen (Gerät)",
        definition="Vom Durchlauferhitzer gemeldeter Gesamtzähler der Zapfvorgänge seit Inbetriebnahme; bei älterer Firmware ggf. unzuverlässig",
        unit=None,
        state_class=SensorStateClass.TOTAL_INCREASING,
        device_class=None,
        entity_category=None,
    ),
    SensorDefinition(
        system_name="number_of_watertaps",
        name="Verfügbare Zapfprotokolle",
        definition="Anzahl der vom HomeServer gelieferten Zapfprotokolle",
        unit=None,
        state_class=None,
        device_class=None,
        entity_category=None,
    ),
    SensorDefinition(
        system_name="usage_time",
        name="Gesamt-Nutzungsdauer",
        definition="Gesamte Nutzungsdauer aller Zapfungen seit Inbetriebnahme",
        unit=UnitOfTime.MINUTES,
        state_class=SensorStateClass.TOTAL_INCREASING,
        device_class=None,
        entity_category=None,
    ),
    SensorDefinition(
        system_name="consumption_energy",
        name="Gesamt-Energieverbrauch",
        definition="Gesamter Energieverbrauch aller Zapfungen seit Inbetriebnahme",
        unit=UnitOfEnergy.KILO_WATT_HOUR,
        state_class=SensorStateClass.TOTAL_INCREASING,
        device_class=SensorDeviceClass.ENERGY,
        entity_category=None,
    ),
    SensorDefinition(
        system_name="consumption_water",
        name="Gesamt-Wasserverbrauch",
        definition="Gesamter Wasserverbrauch aller Zapfungen seit Inbetriebnahme",
        unit=UnitOfVolume.LITERS,
        state_class=SensorStateClass.TOTAL_INCREASING,
        device_class=SensorDeviceClass.WATER,
        entity_category=None,
    ),
]


def _create_sensors_for_homeserver(
    homeserver_name, homeserver_ip_address, homeserver_id, heater_id, hass
):
    _entities = []
    for _sensor in _sensors:
        _LOGGER.debug("Adding Sensor: %s for homeserver %s", _sensor, homeserver_name)
        _entities.append(
            ClageHomeserverSensor(
                coordinator=hass.data[DOMAIN]["coordinator"],
                homeserver_name=homeserver_name,
                homeserver_ip_address=homeserver_ip_address,
                homeserver_id=homeserver_id,
                heater_id=heater_id,
                name=_sensor.name,
                attribute=_sensor.system_name,
                unit=_sensor.unit,
                state_class=_sensor.state_class,
                device_class=_sensor.device_class,
                entity_category=_sensor.entity_category,
            )
        )
    return _entities


async def async_setup_entry(
    hass: core.HomeAssistant,
    config_entry: config_entries.ConfigEntry,
    async_add_entities,
):
    """Set up CLAGE homeserver Sensor platform."""

    _LOGGER.debug("Setup sensors")
    _config = config_entry.as_dict()["data"]

    homeserver_name = _config.get(CONF_NAME, config_entry.title)

    _LOGGER.debug("homeserver name: %s", homeserver_name)
    async_add_entities(
        _create_sensors_for_homeserver(
            homeserver_name,
            _config[CONF_HOMESERVER_IP_ADDRESS],
            _config[CONF_HOMESERVER_ID],
            _config[CONF_HEATER_ID],
            hass,
        )
    )


async def async_setup_platform(hass, config, async_add_entities, discovery_info=None):
    """Set up CLAGE Homeserver sensor platform."""
    _LOGGER.debug("setup_platform")
    if discovery_info is None:
        return

    homeservers = discovery_info[CONF_HOMESERVERS]

    entities = []
    for homeserver in homeservers:
        homeserver_name = homeserver[0][CONF_NAME]
        _LOGGER.debug("homeserver name: %s", homeserver_name)
        entities.extend(
            _create_sensors_for_homeserver(
                homeserver_name,
                homeserver[0][CONF_HOMESERVER_IP_ADDRESS],
                homeserver[0][CONF_HOMESERVER_ID],
                homeserver[0][CONF_HEATER_ID],
                hass,
            )
        )

    async_add_entities(entities)


class ClageHomeserverSensor(CoordinatorEntity, SensorEntity):
    """Management of all sensors of the CLAGE Homeserver."""

    def __init__(
        self,
        coordinator,
        homeserver_name,
        homeserver_ip_address,
        homeserver_id,
        heater_id,
        name,
        attribute,
        unit,
        state_class,
        device_class,
        entity_category,
    ):
        """Initializes the CLAGE Homeserver sensors."""

        super().__init__(coordinator)
        self.homeservername = homeserver_name
        self.homeserver_ip_address = homeserver_ip_address
        self.homeserver_id = homeserver_id
        self.heater_id = heater_id
        self._name = name
        self._attribute = attribute
        self._unit = unit
        self._attr_state_class = state_class
        self._attr_device_class = device_class
        if entity_category is not None:
            self._attr_entity_category = entity_category

    @property
    def device_info(self):
        return {
            "identifiers": {(DOMAIN, self.homeservername)},
            "name": self.homeservername,
            "manufacturer": "CLAGE GmbH",
            "model": f"DSX Touch {self.heater_id}@{self.homeserver_id}",
            "configuration_url": f"https://{self.homeserver_ip_address}",
        }

    @property
    def name(self):
        """Return the name of the sensor."""
        return self._name

    @property
    def unique_id(self):
        """Return the unique_id of the sensor."""
        return f"{self.homeservername}_{self._attribute}"

    @property
    def native_value(self):
        """Return the state of the sensor."""
        value = self.coordinator.data.get(self.homeservername, {}).get(
            self._attribute
        )
        if self._attribute == "homeserver_time" and isinstance(value, str):
            try:
                return datetime.fromisoformat(value)
            except ValueError:
                return None
        return value

    @property
    def native_unit_of_measurement(self):
        """Return the unit of measurement."""
        return self._unit
