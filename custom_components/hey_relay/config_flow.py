"""Config flow for the Hey Relay (hey.relay.h100) integration."""
from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow
from homeassistant.data_entry_flow import FlowResult

from .const import (
    CONF_DID,
    CONF_IP,
    CONF_MODEL,
    CONF_NAME,
    CONF_TOKEN,
    DEFAULT_NAME,
    DEFAULT_TIMEOUT,
    DOMAIN,
    MODEL_H100,
)
from .miio_core import MiioError, MiioLocal, probe_blocking

LOGGER = logging.getLogger(__name__)

STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_IP): str,
        vol.Required(CONF_TOKEN): str,
        vol.Required(CONF_NAME, default=DEFAULT_NAME): str,
    }
)


class HeyRelayConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle the UI setup for one breaker."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        errors: dict[str, str] = {}

        if user_input is not None:
            data = dict(user_input)
            data[CONF_IP] = data[CONF_IP].strip()
            data[CONF_TOKEN] = data[CONF_TOKEN].strip().lower()

            try:
                info = await self.hass.async_add_executor_job(
                    self._validate, data[CONF_IP], data[CONF_TOKEN]
                )
            except MiioError as err:
                LOGGER.warning("validation failed for %s: %s", data[CONF_IP], err)
                errors["base"] = "cannot_connect"
            except Exception:  # noqa: BLE001
                LOGGER.exception("unexpected error while validating %s", data[CONF_IP])
                errors["base"] = "unknown"
            else:
                # The device id only exists in the handshake reply, never in
                # miIO.info. Fall back to the IP so the unique id is unique.
                did = str(info.get(CONF_DID) or data[CONF_IP])
                data[CONF_DID] = did
                data[CONF_MODEL] = info.get("model") or MODEL_H100

                await self.async_set_unique_id(did)
                self._abort_if_unique_id_configured()

                return self.async_create_entry(
                    title=data.get(CONF_NAME) or DEFAULT_NAME,
                    data=data,
                )

        return self.async_show_form(
            step_id="user", data_schema=STEP_USER_DATA_SCHEMA, errors=errors
        )

    def _validate(self, ip: str, token: str) -> dict[str, Any]:
        hello = probe_blocking(ip, DEFAULT_TIMEOUT)
        if hello is None:
            raise MiioError("no miIO handshake from " + ip)
        did = hello.get("did")
        client = MiioLocal(ip, token, DEFAULT_TIMEOUT, did)
        info = client.request("miIO.info", [])
        if not isinstance(info, dict):
            raise MiioError("unexpected miIO.info reply")
        info[CONF_DID] = str(did or info.get(CONF_DID) or ip)
        return info
