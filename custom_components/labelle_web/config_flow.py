"""Config flow for Labelle Web integration."""

from __future__ import annotations

import logging
from typing import Any
from urllib.parse import urlparse

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import LabelleWebApi, LabelleWebCannotConnect
from .const import CONF_URL, DEFAULT_PORT, DOMAIN

_LOGGER = logging.getLogger(__name__)

STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_URL, default=f"http://localhost:{DEFAULT_PORT}"): str,
    }
)


class LabelleWebConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Labelle Web."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            url = user_input[CONF_URL].rstrip("/")
            unique_id = _normalize_url_id(url)
            await self.async_set_unique_id(unique_id)
            self._abort_if_unique_id_configured()

            session = async_get_clientsession(self.hass)
            api = LabelleWebApi(session, url)

            try:
                health = await api.get_health()
            except LabelleWebCannotConnect:
                errors["base"] = "cannot_connect"
            except Exception:
                _LOGGER.exception("Unexpected error during config flow")
                errors["base"] = "unknown"
            else:
                return self.async_create_entry(
                    title=f"Labelle Web ({urlparse(url).hostname})",
                    data={CONF_URL: url},
                    description_placeholders={
                        "version": health.get("version", "unknown")
                    },
                )

        return self.async_show_form(
            step_id="user",
            data_schema=STEP_USER_DATA_SCHEMA,
            errors=errors,
        )


def _normalize_url_id(url: str) -> str:
    """Create a stable unique ID from a URL."""
    parsed = urlparse(url)
    host = parsed.hostname or ""
    port = parsed.port or DEFAULT_PORT
    return f"{host}:{port}"
