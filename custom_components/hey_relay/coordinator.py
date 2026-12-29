"""Data update coordinator for Hey Relay (hey.relay.h100)."""
from __future__ import annotations

import logging
from datetime import timedelta

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import (
    DEFAULT_SCAN_INTERVAL,
    DEFAULT_TIMEOUT,
    DOMAIN,
    PROP_SWITCH,
    READ_PROPS,
)
from .miio_core import MiioError, MiioLocal

LOGGER = logging.getLogger(__name__)


class HeyRelayCoordinator(DataUpdateCoordinator[dict]):
    """Poll the relay over the local miIO protocol."""

    def __init__(
        self,
        hass: HomeAssistant,
        ip: str,
        token: str,
        did: str,
        name: str,
    ) -> None:
        super().__init__(
            hass,
            LOGGER,
            name=f"{DOMAIN} {name}",
            update_interval=timedelta(seconds=DEFAULT_SCAN_INTERVAL),
        )
        self._ip = ip
        self._token = token
        self._did = did

    async def _async_update_data(self) -> dict:
        try:
            return await self.hass.async_add_executor_job(self._read)
        except MiioError as err:
            raise UpdateFailed(f"cannot read {self._ip}: {err}") from err

    def _read(self) -> dict:
        client = MiioLocal(self._ip, self._token, DEFAULT_TIMEOUT, self._did)
        return client.get_properties(READ_PROPS)

    async def async_set_power(self, on: bool) -> None:
        """Switch the breaker on or off, then refresh the state."""
        await self.hass.async_add_executor_job(self._write_power, on)
        await self.async_request_refresh()

    def _write_power(self, on: bool) -> None:
        client = MiioLocal(self._ip, self._token, DEFAULT_TIMEOUT, self._did)
        siid, piid = PROP_SWITCH
        client.request(
            "set_properties",
            [{"did": self._did, "siid": siid, "piid": piid, "value": bool(on)}],
        )
