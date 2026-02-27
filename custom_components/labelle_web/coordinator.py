"""DataUpdateCoordinator for Labelle Web."""

from __future__ import annotations

import logging
from datetime import timedelta

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import LabelleWebApi, LabelleWebApiError

_LOGGER = logging.getLogger(__name__)

SCAN_INTERVAL = timedelta(seconds=30)


class LabelleWebCoordinator(DataUpdateCoordinator[dict]):
    """Polls /api/health to track server availability."""

    def __init__(self, hass: HomeAssistant, api: LabelleWebApi) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name="Labelle Web Health",
            update_interval=SCAN_INTERVAL,
        )
        self.api = api

    async def _async_update_data(self) -> dict:
        try:
            return await self.api.get_health()
        except LabelleWebApiError as err:
            raise UpdateFailed(f"Error communicating with Labelle Web: {err}") from err
