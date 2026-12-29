"""Sensors for Hey Relay (hey.relay.h100)."""
from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    UnitOfElectricCurrent,
    UnitOfElectricPotential,
    UnitOfEnergy,
    UnitOfPower,
    UnitOfTemperature,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    CONF_DID,
    CONF_IP,
    CONF_MODEL,
    CONF_NAME,
    DOMAIN,
    MANUFACTURER,
    MODEL_H100,
    PROP_CURRENT,
    PROP_ENERGY,
    PROP_LEAKAGE,
    PROP_POWER,
    PROP_TEMPERATURE,
    PROP_VOLTAGE,
    SCALE_CURRENT,
    SCALE_ENERGY,
    SCALE_POWER,
)
from .coordinator import HeyRelayCoordinator


@dataclass(frozen=True, kw_only=True)
class HeyRelaySensorDescription(SensorEntityDescription):
    """Sensor description holding the MIoT property and its scale."""

    prop: tuple[int, int] = (0, 0)
    scale: float = 1.0
    digits: int = 2


SENSORS: tuple[HeyRelaySensorDescription, ...] = (
    HeyRelaySensorDescription(
        key="voltage",
        name="电压",
        prop=PROP_VOLTAGE,
        device_class=SensorDeviceClass.VOLTAGE,
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        state_class=SensorStateClass.MEASUREMENT,
        digits=0,
    ),
    HeyRelaySensorDescription(
        key="current",
        name="电流",
        prop=PROP_CURRENT,
        scale=SCALE_CURRENT,
        device_class=SensorDeviceClass.CURRENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        state_class=SensorStateClass.MEASUREMENT,
        digits=2,
    ),
    HeyRelaySensorDescription(
        key="power",
        name="功率",
        prop=PROP_POWER,
        scale=SCALE_POWER,
        device_class=SensorDeviceClass.POWER,
        native_unit_of_measurement=UnitOfPower.WATT,
        state_class=SensorStateClass.MEASUREMENT,
        digits=0,
    ),
    HeyRelaySensorDescription(
        key="energy",
        name="总电量",
        prop=PROP_ENERGY,
        scale=SCALE_ENERGY,
        device_class=SensorDeviceClass.ENERGY,
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        state_class=SensorStateClass.TOTAL_INCREASING,
        digits=3,
    ),
    HeyRelaySensorDescription(
        key="leakage",
        name="漏电电流",
        prop=PROP_LEAKAGE,
        device_class=SensorDeviceClass.CURRENT,
        native_unit_of_measurement=UnitOfElectricCurrent.MILLIAMPERE,
        state_class=SensorStateClass.MEASUREMENT,
        digits=1,
    ),
    HeyRelaySensorDescription(
        key="temperature",
        name="设备温度",
        prop=PROP_TEMPERATURE,
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        digits=1,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: HeyRelayCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        HeyRelaySensor(coordinator, entry, description) for description in SENSORS
    )


class HeyRelaySensor(CoordinatorEntity[HeyRelayCoordinator], SensorEntity):
    """One measurement of the breaker."""

    _attr_has_entity_name = True

    entity_description: HeyRelaySensorDescription

    def __init__(
        self,
        coordinator: HeyRelayCoordinator,
        entry: ConfigEntry,
        description: HeyRelaySensorDescription,
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = (
            "hey_relay_" + str(entry.data[CONF_DID]) + "_" + description.key
        )
        self._attr_device_info = {
            "identifiers": {(DOMAIN, str(entry.data[CONF_DID]))},
            "name": entry.data.get(CONF_NAME, MODEL_H100),
            "manufacturer": MANUFACTURER,
            "model": entry.data.get(CONF_MODEL, MODEL_H100),
            "configuration_url": "http://" + str(entry.data[CONF_IP]),
        }

    @property
    def native_value(self) -> float | None:
        data = self.coordinator.data or {}
        raw = data.get(self.entity_description.prop)
        if raw is None:
            return None
        try:
            value = float(raw) * self.entity_description.scale
        except (TypeError, ValueError):
            return None
        return round(value, self.entity_description.digits)
