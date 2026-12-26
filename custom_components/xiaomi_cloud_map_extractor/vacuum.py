"""Optional local JONR P20 Pro control for YAML installations."""
import asyncio
from datetime import timedelta
import re

import voluptuous as vol
from homeassistant.components.vacuum import (
    PLATFORM_SCHEMA as BASE_SCHEMA, StateVacuumEntity, VacuumActivity,
    VacuumEntityFeature as Feature,
)
from homeassistant.helpers import config_validation as cv
from homeassistant.exceptions import HomeAssistantError

from .jonr.device import XtlVacuumDevice

SCAN_INTERVAL = timedelta(seconds=30)
PLATFORM_SCHEMA = BASE_SCHEMA.extend({
    vol.Required("host"): cv.string,
    vol.Required("token"): vol.All(cv.string, vol.Match(re.compile(r"^[0-9a-fA-F]{32}\Z"))),
    vol.Optional("name", default="JONR P20 Pro"): cv.string,
})


async def async_setup_platform(hass, config, async_add_entities, discovery_info=None):
    device = await hass.async_add_executor_job(
        XtlVacuumDevice, config["host"], config["token"], "xtl.vacuum.xm2216"
    )
    async_add_entities([JonrVacuum(device, config["name"])], True)


class JonrVacuum(StateVacuumEntity):
    _attr_supported_features = (
        Feature.START | Feature.PAUSE | Feature.STOP | Feature.STATE
        | Feature.RETURN_HOME | Feature.LOCATE
    )

    def __init__(self, device, name):
        self._device = device
        self._attr_name = name
        self._lock = asyncio.Lock()

    async def async_update(self):
        async with self._lock:
            try:
                status = await self.hass.async_add_executor_job(self._device.status)
            except Exception:
                self._attr_available = False
                raise
            self._attr_available = True
            self._attr_activity = (
                VacuumActivity.CLEANING if status.activity == "localizing"
                else next((a for a in VacuumActivity if a.value == status.activity), None)
            )
            self._attr_extra_state_attributes = {
                key: value for key, value in vars(status).items()
                if key in ("battery", "fault", "clean_area", "clean_time",
                           "station_status_raw", "station_error_raw", "raw_status")
                or key.endswith("_life")
            }

    async def _command(self, method):
        async with self._lock:
            try:
                await self.hass.async_add_executor_job(method)
            except Exception as exc:
                raise HomeAssistantError("JONR command failed") from exc
        self.async_schedule_update_ha_state(True)

    async def async_start(self):
        await self._command(self._device.start)

    async def async_pause(self):
        await self._command(self._device.pause)

    async def async_stop(self, **kwargs):
        await self._command(self._device.stop)

    async def async_return_to_base(self, **kwargs):
        await self._command(self._device.return_home)

    async def async_locate(self, **kwargs):
        await self._command(self._device.locate)
