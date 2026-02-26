"""Async API client for Labelle Web."""

from __future__ import annotations

import aiohttp

from .const import ENDPOINT_HEALTH, ENDPOINT_PREVIEW, ENDPOINT_PRINT, ENDPOINT_PRINTERS


class LabelleWebApiError(Exception):
    """Base exception for Labelle Web API errors."""


class LabelleWebCannotConnect(LabelleWebApiError):
    """Exception raised when connection fails."""


class LabelleWebApi:
    """Async wrapper for the Labelle Web REST API."""

    def __init__(self, session: aiohttp.ClientSession, base_url: str) -> None:
        self._session = session
        self._base_url = base_url.rstrip("/")

    async def get_health(self) -> dict:
        """GET /api/health — lightweight server check."""
        return await self._get(ENDPOINT_HEALTH)

    async def get_printers(self) -> list[dict]:
        """GET /api/printers — list connected printers."""
        return await self._get(ENDPOINT_PRINTERS)

    async def print_label(
        self, widgets: list, settings: dict | None = None
    ) -> dict:
        """POST /api/print — print a label."""
        payload: dict = {"widgets": widgets}
        if settings:
            payload["settings"] = settings
        return await self._post(ENDPOINT_PRINT, payload)

    async def get_preview(
        self, widgets: list, settings: dict | None = None
    ) -> bytes:
        """POST /api/preview — get a PNG preview."""
        payload: dict = {"widgets": widgets}
        if settings:
            payload["settings"] = settings
        return await self._post_bytes(ENDPOINT_PREVIEW, payload)

    async def _get(self, path: str) -> dict:
        try:
            async with self._session.get(f"{self._base_url}{path}") as resp:
                resp.raise_for_status()
                return await resp.json()
        except (aiohttp.ClientError, TimeoutError) as err:
            raise LabelleWebCannotConnect(
                f"Error connecting to {self._base_url}{path}"
            ) from err

    async def _post(self, path: str, data: dict) -> dict:
        try:
            async with self._session.post(
                f"{self._base_url}{path}", json=data
            ) as resp:
                resp.raise_for_status()
                return await resp.json()
        except (aiohttp.ClientError, TimeoutError) as err:
            raise LabelleWebCannotConnect(
                f"Error connecting to {self._base_url}{path}"
            ) from err

    async def _post_bytes(self, path: str, data: dict) -> bytes:
        try:
            async with self._session.post(
                f"{self._base_url}{path}", json=data
            ) as resp:
                resp.raise_for_status()
                return await resp.read()
        except (aiohttp.ClientError, TimeoutError) as err:
            raise LabelleWebCannotConnect(
                f"Error connecting to {self._base_url}{path}"
            ) from err
