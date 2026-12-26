"""Optional local JONR P20 Pro control for YAML installations."""
import asyncio
from functools import partial
from time import monotonic
from homeassistant.helpers.service import async_register_platform_entity_service
from .const import DOMAIN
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
from .jonr.telemetry import Telemetry

SCAN_INTERVAL = timedelta(seconds=30)
PLATFORM_SCHEMA = BASE_SCHEMA.extend({
    vol.Required("host"): cv.string,
    vol.Optional("status_entity"): cv.entity_id,
    vol.Optional("room_names", default=dict): {vol.Coerce(int): cv.string},
    vol.Optional("room_labels", default=dict): {
        vol.Optional("enabled", default=True): cv.boolean,
        vol.Optional("show_id", default=True): cv.boolean,
        vol.Optional("show_name", default=True): cv.boolean,
        vol.Optional("font_size", default=9): vol.All(vol.Coerce(int), vol.Range(min=6, max=32)),
        vol.Optional("color"): vol.Match(r"^#[0-9a-fA-F]{6}\Z"),
        vol.Optional("background_color"): vol.Match(r"^#[0-9a-fA-F]{6}\Z"),
        vol.Optional("highlight_color"): vol.Match(r"^#[0-9a-fA-F]{6}\Z"),
        vol.Optional("highlight_current_room", default=True): cv.boolean,
    },
    vol.Optional("target_area_m2"): vol.All(vol.Coerce(float), vol.Range(min=0.1, max=10000)),
    vol.Required("token"): vol.All(cv.string, vol.Match(re.compile(r"^[0-9a-fA-F]{32}\Z"))),
    vol.Optional("name", default="JONR P20 Pro"): cv.string,
})


async def async_setup_platform(hass, config, async_add_entities, discovery_info=None):
    device = await hass.async_add_executor_job(
        XtlVacuumDevice, config["host"], config["token"], "xtl.vacuum.xm2216"
    )
    hass.data.setdefault("xcme_jonr_labels", {})[config["host"]] = (
        config["room_labels"], config["room_names"]
    )
    if "status_entity" in config:
        hass.data.setdefault("xcme_jonr_sources", {})[config["host"]] = config["status_entity"]
    for action, schema in (
        ("clean_room", {vol.Required("room_id"): vol.All(vol.Coerce(int), vol.Range(min=1))}),
        ("clean_zone", {vol.Required(key): vol.Coerce(int) for key in ("x1","y1","x2","y2")}),
        ("set_water_level", {vol.Required("level"): vol.In(list(device.core.water_levels))}),
    ):
        if not hass.services.has_service(DOMAIN, action):
            async_register_platform_entity_service(
                hass, DOMAIN, action, entity_domain="vacuum", schema=schema, func="async_"+action
            )
    async_add_entities([JonrVacuum(device, config["name"], config["host"],
                                   config["room_names"], config.get("target_area_m2"))], True)


class JonrVacuum(StateVacuumEntity):
    _attr_supported_features = (
        Feature.START | Feature.PAUSE | Feature.STOP | Feature.STATE
        | Feature.RETURN_HOME | Feature.LOCATE | Feature.FAN_SPEED
    )

    def __init__(self, device, name, host, names=None, target=None):
        self._telemetry = Telemetry(names or {}, target)
        self._host = host
        self._attr_fan_speed_list = list(device.core.fan_speeds)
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
            self._attr_fan_speed = next((name for name, value in self._device.core.fan_speeds.items()
                                         if value == status.fan_speed_raw), None)
            self._attr_activity = (
                VacuumActivity.CLEANING if status.activity == "localizing"
                else next((a for a in VacuumActivity if a.value == status.activity), None)
            )
            self._attr_extra_state_attributes = {
                key: value for key, value in vars(status).items()
                if key in ("battery", "fault", "clean_area", "clean_time",
                           "station_status_raw", "station_error_raw", "raw_status")
                or key.endswith("_life") or key == "water_level_raw"
            }
            info = self.hass.data.get("xcme_jonr_maps", {}).get(self._host)
            self._attr_extra_state_attributes.update(self._telemetry.update(status, info, monotonic()))
            if info:
                self._attr_extra_state_attributes.update(zone_bounds=info[1], room_ids=info[2])

    def _map(self):
        info = self.hass.data.get("xcme_jonr_maps", {}).get(self._host)
        if not info or monotonic() - info[0] > 120:
            raise HomeAssistantError("No current JONR map for this host")
        return info

    async def async_clean_room(self, room_id):
        if str(room_id) not in self._map()[2]:
            raise HomeAssistantError("Unknown room_id")
        await self._command(partial(self._device.clean_segments, [room_id]))

    async def async_clean_zone(self, x1, y1, x2, y2):
        left, top, right, bottom = self._map()[1]
        if not (left <= x1 < x2 <= right and top <= y1 < y2 <= bottom):
            raise HomeAssistantError("Invalid zone: check zone_bounds")
        await self._command(partial(self._device.start_zone_clean, [(x1,y1,x2,y2)]))

    async def async_set_water_level(self, level):
        await self._command(partial(self._device.set_water_level, level))

    async def async_set_fan_speed(self, fan_speed, **kwargs):
        if fan_speed not in self._attr_fan_speed_list:
            raise HomeAssistantError("Unknown JONR fan speed")
        await self._command(partial(self._device.set_fan_speed, fan_speed))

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
