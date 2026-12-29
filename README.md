# Home Assistant integration for the water heater CLAGE DSX Touch connected through a Clage Homeserver

[![hacs_badge](https://img.shields.io/badge/HACS-Default-orange.svg)](https://github.com/custom-components/hacs)
[![Validate with hassfest](https://github.com/klacol/homeassistant-clage_homeserver/actions/workflows/hassfest.yaml/badge.svg)](https://github.com/klacol/homeassistant-clage_homeserver/actions/workflows/hassfest.yaml)

Integration for Homeassistant to view and Control the Clage Homeserver for continuous electric waterheaters via the local ip-interface via API Version 1.4.

## Features
- Register in Home Assistant in the UI based configuration flow (no yaml)
- Show sensor values from the heater
- Change the water temperature of the heater
- Change connection settings (IP address, password) after setup via Options
- No cloud connection needed to control the heater - only local ip-access needed.

# Installation

## Option 1: Install it through HACS (recommended)
[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=klacol&repository=homeassistant-clage_homeserver&category=integration)

## Option 2: Install it manually

- Clone this repository
```
git clone https://github.com/klacol/homeassistant-clage_homeserver.git
```
- Copy the content of the `custom_components`-Folder to the `custom_components` folder of your home-assistant installation

```
# mkdir -p <your-ha-config-dir>/custom_components
# cp -r custom_components/clage_homeserver <your-ha-config-dir>/custom_components
```

- Restart Home Assistant
- Go to Settings → Devices & Services → Add Integration → search for "CLAGE Homeserver"

# Configuration

## Setup via UI

1. Go to **Settings → Devices & Services → Add Integration**
2. Search for **CLAGE Homeserver**
3. Enter:
   - **Name**: A name for your homeserver (e.g. `dsx_server_keller`)
   - **IP Address**: The local IP of the homeserver (e.g. `192.168.0.78`)
   - **Homeserver ID**: Found in CLAGE Smart-Control App under Settings/Devices/DSX Server/Server ID
   - **Heater ID**: Found in CLAGE Smart-Control App under Settings/Devices/DSX Touch/Device ID
   - **Password**: The app password (default: `smart`)

## Changing Settings After Setup

Go to **Settings → Devices & Services → CLAGE Homeserver → Configure** to change the IP address, IDs, or password without removing the integration.

# Setting the Temperature

## Via Developer Tools (Actions)

1. Go to **Developer Tools → Actions**
2. Search for `clage_homeserver.set_temperature`
3. Fill in:
   - **homeserver_name**: The name you gave during setup (slugified, e.g. `dsx_server_keller`)
   - **heater_id**: Your heater device ID (e.g. `2016FFEE22`)
   - **temperature**: Target temperature in °C (20-60)

## Via Automation

```yaml
automation:
  - alias: "Set water heater temperature from input"
    trigger:
      - platform: state
        entity_id: input_number.clage_homeserver_temperature
    action:
      - action: clage_homeserver.set_temperature
        data:
          homeserver_name: "dsx_server_keller"
          heater_id: "2016FFEE22"
          temperature: "{{ states('input_number.clage_homeserver_temperature') | int }}"
```

### Helper for temperature slider

Add this to your `configuration.yaml`:

```yaml
input_number:
  clage_homeserver_temperature:
    name: Soll-Temperatur
    min: 20
    max: 60
    initial: 45
    step: 1
unit_of_measurement: °C
```

# Additional Settings

The integration provides additional actions for writable device settings. All of
them require `homeserver_name` and `heater_id`, like `set_temperature`.

- `clage_homeserver.set_flow_limit`: set `value` to `AUTO`, `ECO`, `Aus`, or a
  numeric flow limit in L/min
- `clage_homeserver.set_temperature_limit`: set `temperature` in °C;
  `0` switches the limit off
- `clage_homeserver.set_load_shedding`: set `enabled` to `true` or `false`
- `clage_homeserver.set_sound`: set `enabled` to `true` or `false`

Example:

```yaml
service: clage_homeserver.set_flow_limit
data:
  homeserver_name: dsx_server_keller
  heater_id: "2016FFEE22"
value: "6.5"
```

# Write Access

Reading data always uses the `appuser` account. Some firmware versions reject
write operations with this account and require an installation account such as
`appadmin`. In that case, set the optional **Installation account username** and
**Installation account password** in the integration or its options.

Writes first try `appuser`. On HTTP 403 the integration retries with the
configured installation account and uses it for further writes. Leave both
fields empty to use `appuser` only.

# Firmware Note: Device Lifetime Counters

The sensors **Gesamt-Wasserverbrauch (Gerät)** and **Zapfungen (Gerät)** use
lifetime counters reported by the heater's setup data. On the tested DSX Touch
with firmware 1.0.6, `totalTappings` was unstable and often equal to
`timerPowerOn`, while `totalWaterConsumption` did not increase with new tap
logs. A DSX Touch with firmware 2.1.15 reported both values consistently.

The integration exposes the device-reported values as-is. If you use older
firmware and do not want these unreliable values in Home Assistant, disable the
two sensors in the entity settings. The log-based consumption sensors and the
device energy counter are not affected.

# Upgrading

Version 0.1.23 corrects several sensor values and units. Home Assistant does not
rewrite existing long-term statistics, so older history may still contain values
with the previous scale or unit. If needed, clear the statistics for the affected
sensors in **Settings → Developer tools → Statistics**:

- current flow rate
- current power
- maximum power (status and setup)
- power utilization
- flow limit (status and setup)
- water tap count

The total energy and total water consumption sensors are unchanged.

# Development

The integration is built on the [clage_homeserver](https://github.com/klacol/clage_homeserver) Python library.

Integration tests use the official Home Assistant test package [pytest-homeassistant](https://github.com/home-assistant/core/tree/dev/packages/pytest-homeassistant).

This project uses [uv](https://docs.astral.sh/uv/) for dependency management and
requires Python 3.14.2 or newer.

```bash
uv sync --locked
uv run pytest -q
```

In VS Code, run the default test task **Run Tests** from the task menu.

The Home Assistant test harness requires a Unix environment. On Windows, run the
tests in WSL or a Linux container.
