"""Sensor platform for Labelle Web."""

from __future__ import annotations

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import LabelleWebCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Labelle Web sensor entities."""
    data = hass.data[DOMAIN][entry.entry_id]
    coordinator: LabelleWebCoordinator = data["coordinator"]
    printers: list[dict] = data["printers"]

    entities: list[SensorEntity] = [
        LabelleWebServerSensor(coordinator, entry),
    ]
    for printer in printers:
        entities.append(LabelleWebPrinterSensor(coordinator, entry, printer))

    async_add_entities(entities)


class LabelleWebServerSensor(CoordinatorEntity[LabelleWebCoordinator], SensorEntity):
    """Sensor showing the Labelle Web server status."""

    _attr_has_entity_name = True
    _attr_name = "Server Status"
    _attr_icon = "mdi:printer-wireless"

    def __init__(
        self,
        coordinator: LabelleWebCoordinator,
        entry: ConfigEntry,
    ) -> None:
        super().__init__(coordinator)
        self._entry = entry
        self._attr_unique_id = f"{entry.entry_id}_server_status"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": entry.title,
            "manufacturer": "Labelle",
            "model": "Labelle Web Server",
            "configuration_url": entry.data.get("url"),
        }

    @property
    def native_value(self) -> str:
        """Return server status."""
        if self.coordinator.last_update_success:
            return "ok"
        return "unavailable"

    @property
    def extra_state_attributes(self) -> dict:
        """Return server version and printer count."""
        attrs = {}
        if self.coordinator.data:
            attrs["version"] = self.coordinator.data.get("version")
        entry_data = self.hass.data.get(DOMAIN, {}).get(self._entry.entry_id, {})
        attrs["printer_count"] = len(entry_data.get("printers", []))
        return attrs


class LabelleWebPrinterSensor(CoordinatorEntity[LabelleWebCoordinator], SensorEntity):
    """Sensor showing printer status (ok / unavailable)."""

    _attr_has_entity_name = True
    _attr_icon = "mdi:printer"

    def __init__(
        self,
        coordinator: LabelleWebCoordinator,
        entry: ConfigEntry,
        printer: dict,
    ) -> None:
        super().__init__(coordinator)
        self._printer = printer
        printer_id = printer.get("id", "unknown")
        self._attr_unique_id = f"{entry.entry_id}_{printer_id}"
        self._attr_name = printer.get("name", f"Printer {printer_id}")
        self._attr_extra_state_attributes = {
            "printer_id": printer_id,
            "vendor_id": printer.get("vendor_id"),
            "product_id": printer.get("product_id"),
            "serial_number": printer.get("serial_number"),
        }
        self._attr_device_info = {
            "identifiers": {(DOMAIN, printer_id)},
            "name": self._attr_name,
            "manufacturer": "DYMO",
            "model": printer.get("name", "Label Printer"),
            "via_device": (DOMAIN, entry.entry_id),
        }

    @property
    def native_value(self) -> str:
        """Return 'ok' when the server is reachable."""
        if self.coordinator.last_update_success:
            return "ok"
        return "unavailable"
