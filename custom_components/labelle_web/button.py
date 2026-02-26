"""Button platform for Labelle Web printers."""

from __future__ import annotations

import logging

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .api import LabelleWebApi
from .const import DOMAIN
from .coordinator import LabelleWebCoordinator

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Labelle Web button entities."""
    data = hass.data[DOMAIN][entry.entry_id]
    coordinator: LabelleWebCoordinator = data["coordinator"]
    printers: list[dict] = data["printers"]
    api: LabelleWebApi = data["api"]

    entities = [
        LabelleWebPrintButton(coordinator, entry, printer, api)
        for printer in printers
    ]
    async_add_entities(entities)


class LabelleWebPrintButton(CoordinatorEntity[LabelleWebCoordinator], ButtonEntity):
    """Button that prints a short test label."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: LabelleWebCoordinator,
        entry: ConfigEntry,
        printer: dict,
        api: LabelleWebApi,
    ) -> None:
        super().__init__(coordinator)
        self._api = api
        self._printer = printer
        printer_id = printer.get("id", "unknown")
        self._attr_unique_id = f"{entry.entry_id}_{printer_id}_print"
        self._attr_name = f"{printer.get('name', f'Printer {printer_id}')} Print"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, printer_id)},
        }

    async def async_press(self) -> None:
        """Print a short test label."""
        widgets = [{"type": "text", "content": "Hi"}]
        try:
            await self._api.print_label(widgets)
        except Exception:
            _LOGGER.exception("Failed to print test label")
