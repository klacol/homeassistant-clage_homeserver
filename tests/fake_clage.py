"""Fake CLAGE API client and sample data for integration tests."""

from collections import Counter

from custom_components.clage_homeserver.const import (
    CONF_HEATER_ID,
    CONF_HOMESERVER_ID,
    CONF_HOMESERVER_IP_ADDRESS,
    CONF_NAME,
    CONF_PASSWORD,
    CONF_WRITE_USERNAME,
    CONF_WRITE_PASSWORD,
)

STATUS = {
    "homeserver_version": "1.4",
    "homeserver_error": "OK",
    "homeserver_time": "2026-12-16 20:00:00+00:00",
    "homeserver_success": True,
    "homeserver_cached": False,
    "heater_id": "2016FFEE22",
    "heater_busId": 1,
    "heater_name": "",
    "heater_connected": True,
    "heater_signal": -47,
    "heater_rssi": 0,
    "heater_lqi": 0,
    "heater_status_setpoint": 50.0,
    "heater_status_tLimit": 55.0,
    "heater_status_tIn": 15.0,
    "heater_status_tOut": 45.0,
    "heater_status_tP1": 0.0,
    "heater_status_tP2": 0.0,
    "heater_status_tP3": 0.0,
    "heater_status_tP4": 0.0,
    "heater_status_flow": 5.8,
    "heater_status_flowMax": "AUTO",
    "heater_status_valvePos": 34,
    "heater_status_valveFlags": 0,
    "heater_status_power": 15.4,
    "heater_status_powerMax": 21.0,
    "heater_status_power100": 75.0,
    "heater_status_fillingLeft": 0,
    "heater_status_flags": 1,
    "heater_status_sysFlags": 8,
    "heater_status_error": "OK",
}

SETUP = {
    "heater_setup_swVersion": "1.0.6",
    "heater_setup_serialDevice": "520343-005563",
    "heater_setup_serialPowerUnit": "",
    "heater_setup_flowMax": "AUTO",
    "heater_setup_loadShedding": 0.0,
    "heater_setup_scaldProtection": 0.0,
    "heater_setup_sound": 1,
    "heater_setup_fcpAddr": 0,
    "heater_setup_powerCosts": 0.0,
    "heater_setup_powerMax": 21.0,
    "heater_setup_calValue": 2737.0,
    "heater_setup_timerPowerOn": 48138.0,
    "heater_setup_timerLifetime": 49189.0,
    "heater_setup_timerStandby": 78.6,
    "heater_setup_totalPowerConsumption": 323.76,
    "heater_setup_totalWaterConsumption": 23329.0,
    "heater_setup_totalTappings": 14450,
}

TOTALS = {
    "number_of_watertaps": 5,
    "usage_time": 10.0,
    "consumption_energy": 1.5,
    "consumption_water": 20.0,
}

ENTRY_DATA = {
    CONF_NAME: "test_homeserver",
    CONF_HOMESERVER_IP_ADDRESS: "192.168.0.78",
    CONF_HOMESERVER_ID: "F8F005DB0CD7",
    CONF_HEATER_ID: "2016FFEE22",
    CONF_PASSWORD: "smart",
    CONF_WRITE_USERNAME: "",
    CONF_WRITE_PASSWORD: "",
}


class FakeClageHomeServer:
    """Fake CLAGE client used by the integration tests."""

    instances = []
    status = STATUS
    setup = SETUP
    totals = TOTALS

    def __init__(self, *args, **kwargs):
        self.args = args
        self.kwargs = kwargs
        self.ipAddress = kwargs.get("ipAddress", args[0] if len(args) > 0 else None)
        self.homeserverId = kwargs.get(
            "homeserverId", args[1] if len(args) > 1 else None
        )
        self.heaterId = kwargs.get("heaterId", args[2] if len(args) > 2 else None)
        self.writeUsername = kwargs.get(
            "writeUsername", args[4] if len(args) > 4 else None
        )
        self.writePassword = kwargs.get(
            "writePassword", args[5] if len(args) > 5 else None
        )
        self.calls = Counter()
        self.last_temperature = None
        self.last_flow_limit = None
        self.last_temperature_limit = None
        self.last_load_shedding = None
        self.last_sound = None
        FakeClageHomeServer.instances.append(self)

    def requestStatus(self):
        self.calls["status"] += 1
        return dict(self.status)

    def requestSetup(self):
        self.calls["setup"] += 1
        return dict(self.setup)

    def GetConsumptionTotals(self):
        self.calls["totals"] += 1
        return dict(self.totals)

    def setTemperature(self, temperature):
        self.calls["set_temperature"] += 1
        self.last_temperature = temperature
        return dict(self.status)

    def setFlowMax(self, value):
        self.calls["set_flow_limit"] += 1
        self.last_flow_limit = value
        return dict(self.setup)

    def setScaldProtection(self, temperature):
        self.calls["set_temperature_limit"] += 1
        self.last_temperature_limit = temperature
        return dict(self.setup)

    def setLoadShedding(self, enabled):
        self.calls["set_load_shedding"] += 1
        self.last_load_shedding = enabled
        return dict(self.setup)

    def setSound(self, enabled):
        self.calls["set_sound"] += 1
        self.last_sound = enabled
        return dict(self.setup)
