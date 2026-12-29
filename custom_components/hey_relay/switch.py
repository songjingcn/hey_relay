"""Switch platform for Hey Relay (hey.relay.h100)."""
from __future__ import annotations

import logging

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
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
    PROP_SWITCH,
)
from .coordinator import HeyRelayCoordinator

LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: HeyRelayCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([HeyRelaySwitch(coordinator, entry)])


class HeyRelaySwitch(CoordinatorEntity[HeyRelayCoordinator], SwitchEntity):
    """Main breaker switch."""

    _attr_has_entity_name = True
    _attr_name = None

    def __init__(self, coordinator: HeyRelayCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = "hey_relay_" + str(entry.data[CONF_DID])
        self._attr_device_info = {
            "identifiers": {(DOMAIN, str(entry.data[CONF_DID]))},
            "name": entry.data.get(CONF_NAME, MODEL_H100),
            "manufacturer": MANUFACTURER,
            "model": entry.data.get(CONF_MODEL, MODEL_H100),
            "configuration_url": "http://" + str(entry.data[CONF_IP]),
        }

    @property
    def is_on(self) -> bool | None:
        if not self.coordinator.data:
            return None
        return bool(self.coordinator.data.get(PROP_SWITCH))

    async def async_turn_on(self, **kwargs) -> None:
        await self.coordinator.async_set_power(True)

    async def async_turn_off(self, **kwargs) -> None:
        await self.coordinator.async_set_power(False)
