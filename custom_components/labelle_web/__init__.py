"""The Labelle Web integration."""

from __future__ import annotations

import logging

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import LabelleWebApi
from .const import CONF_URL, DOMAIN
from .coordinator import LabelleWebCoordinator

_LOGGER = logging.getLogger(__name__)

PLATFORMS = ["sensor", "button"]

SERVICE_PRINT_LABEL = "print_label"
SERVICE_PREVIEW = "preview"
SERVICE_REFRESH_PRINTERS = "refresh_printers"

PRINT_LABEL_SCHEMA = vol.Schema(
    {
        vol.Required("widgets"): list,
        vol.Optional("settings"): dict,
        vol.Optional("printer_id"): str,
    }
)

PREVIEW_SCHEMA = vol.Schema(
    {
        vol.Required("widgets"): list,
        vol.Optional("settings"): dict,
    }
)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Labelle Web from a config entry."""
    session = async_get_clientsession(hass)
    api = LabelleWebApi(session, entry.data[CONF_URL])

    coordinator = LabelleWebCoordinator(hass, api)
    await coordinator.async_config_entry_first_refresh()

    # Fetch printers once at setup
    try:
        printers = await api.get_printers()
    except Exception:
        _LOGGER.warning("Could not fetch printers; will create entities on refresh")
        printers = []

    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN][entry.entry_id] = {
        "api": api,
        "coordinator": coordinator,
        "printers": printers,
    }

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    # Register services once (shared across all config entries)
    if not hass.services.has_service(DOMAIN, SERVICE_PRINT_LABEL):
        _register_services(hass)

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)

    # Remove services if no entries remain
    if not hass.data[DOMAIN]:
        hass.data.pop(DOMAIN)
        hass.services.async_remove(DOMAIN, SERVICE_PRINT_LABEL)
        hass.services.async_remove(DOMAIN, SERVICE_PREVIEW)
        hass.services.async_remove(DOMAIN, SERVICE_REFRESH_PRINTERS)

    return unload_ok


def _register_services(hass: HomeAssistant) -> None:
    """Register integration services."""

    async def handle_print_label(call: ServiceCall) -> None:
        widgets = call.data["widgets"]
        settings = call.data.get("settings")
        printer_id = call.data.get("printer_id")

        api = _get_api(hass, printer_id)
        if api is None:
            _LOGGER.error("No Labelle Web instance found")
            return

        try:
            await api.print_label(widgets, settings)
        except Exception:
            _LOGGER.exception("Failed to print label")

    async def handle_preview(call: ServiceCall) -> None:
        widgets = call.data["widgets"]
        settings = call.data.get("settings")

        api = _get_api(hass)
        if api is None:
            _LOGGER.error("No Labelle Web instance found")
            return

        try:
            await api.get_preview(widgets, settings)
        except Exception:
            _LOGGER.exception("Failed to get preview")

    async def handle_refresh_printers(call: ServiceCall) -> None:
        for entry_id, data in hass.data.get(DOMAIN, {}).items():
            api: LabelleWebApi = data["api"]
            try:
                printers = await api.get_printers()
                data["printers"] = printers
                _LOGGER.info(
                    "Refreshed printers for %s: %d found", entry_id, len(printers)
                )
            except Exception:
                _LOGGER.exception("Failed to refresh printers for %s", entry_id)

    hass.services.async_register(
        DOMAIN, SERVICE_PRINT_LABEL, handle_print_label, schema=PRINT_LABEL_SCHEMA
    )
    hass.services.async_register(
        DOMAIN, SERVICE_PREVIEW, handle_preview, schema=PREVIEW_SCHEMA
    )
    hass.services.async_register(
        DOMAIN, SERVICE_REFRESH_PRINTERS, handle_refresh_printers
    )


def _get_api(hass: HomeAssistant, printer_id: str | None = None) -> LabelleWebApi | None:
    """Get the API instance, optionally matching a printer_id."""
    entries = hass.data.get(DOMAIN, {})
    if not entries:
        return None

    if printer_id:
        for data in entries.values():
            for printer in data.get("printers", []):
                if printer.get("id") == printer_id:
                    return data["api"]

    # Fall back to the first entry
    return next(iter(entries.values()))["api"]
