"""Setup for the Hey Relay (hey.relay.h100) integration."""
from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .const import CONF_DID, CONF_IP, CONF_MODEL, CONF_NAME, CONF_TOKEN, DOMAIN
from .coordinator import HeyRelayCoordinator

LOGGER = logging.getLogger(__name__)

PLATFORMS = [Platform.SWITCH, Platform.SENSOR]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up one breaker from a config entry."""
    coordinator = HeyRelayCoordinator(
        hass,
        entry.data[CONF_IP],
        entry.data[CONF_TOKEN],
        entry.data[CONF_DID],
        entry.data.get(CONF_NAME, DOMAIN),
    )
    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)
    return unload_ok
