"""Optional local JONR P20 Pro control for YAML installations."""
import asyncio
from pathlib import Path
from homeassistant.components.http import StaticPathConfig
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
from .jonr.stop import stop_actions, start_cycle, stop_cycle
from .jonr.spec.profiles.xtl import xtl_dnd_label, xtl_dnd_merged, xtl_parse_dnd
from .jonr.settings import SETTINGS, read_settings, setting_command
from .jonr.resource import schedule_resource, VERSION

SCAN_INTERVAL = timedelta(seconds=30)
PLATFORM_SCHEMA = BASE_SCHEMA.extend({
    vol.Required("host"): cv.string,
    vol.Optional("status_entity"): cv.entity_id,
    vol.Optional("room_names", default=dict): {vol.Coerce(int): cv.string},
    vol.Optional("room_labels", default=dict): {
        vol.Optional("enabled", default=True): cv.boolean,
        vol.Optional("interactive", default=True): cv.boolean,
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


async def async_setup_entry(hass, entry, async_add_entities):
    config = PLATFORM_SCHEMA({"platform": DOMAIN, "host": entry.data["host"],
                              "token": entry.data["token"]})
    await _setup(hass, config, async_add_entities, entry.entry_id)


async def async_setup_platform(hass, config, async_add_entities, discovery_info=None):
    await _setup(hass, config, async_add_entities)


async def _setup(hass, config, async_add_entities, entry_id=None):
    async with hass.data.setdefault("xcme_card_lock", asyncio.Lock()):
        if not hass.data.get("xcme_card_registered"):
            await hass.http.async_register_static_paths([
                StaticPathConfig("/xcme-jonr.js", str(Path(__file__).with_name("jonr-card.js")), False)
            ])
            hass.data["xcme_card_registered"] = True
            schedule_resource(hass)
    device = await hass.async_add_executor_job(
        XtlVacuumDevice, config["host"], config["token"], "xtl.vacuum.xm2216"
    )
    hass.data.setdefault("xcme_jonr_labels", {})[config["host"]] = (
        config["room_labels"], config["room_names"]
    )
    if "status_entity" in config:
        hass.data.setdefault("xcme_jonr_sources", {})[config["host"]] = config["status_entity"]
    for action, schema in (
        ("refresh_maps", {}),
        ("switch_floor", {vol.Required("map_id"): vol.All(int, vol.Range(min=1)),
                          vol.Required("current"): cv.string}),
        ("start_mapping", {vol.Required("mode"): vol.In(["quick", "clean"]),
                           vol.Required("confirm_overwrite"): vol.In(["OVERWRITE"])}),
        ("reset_consumable", {vol.Required("consumable"): vol.In(
            ["filter", "rollBrush", "sideBrush", "mop", "dustbag"])}),
        ("start_station", {vol.Required("cycle"): vol.In(["empty", "dry", "wash"])}),
        ("stop_station", {vol.Required("cycle"): vol.In(["empty", "dry", "wash"])}),
        ("set_quiet_hours", {vol.Required(k): vol.Match(r"^(?:[01][0-9]|2[0-3]):[0-5][0-9]$")
                             for k in ("start", "end")}),
        ("configure_robot", {vol.Required("setting"): vol.In(list(SETTINGS)),
                             vol.Required("value"): vol.Coerce(str)}),
        ("clean_rooms", {
            vol.Required("room_ids"): vol.All([vol.All(int, vol.Range(min=3, max=63))],
                                               vol.Length(min=1, max=61), vol.Unique()),
            vol.Required("mode"): vol.In(["sweep", "mop", "both", "sweep_then_mop"]),
            vol.Required("map_id"): cv.string,
            vol.Optional("passes"): vol.In([1, 2]),
        }),
        ("clean_room", {vol.Required("room_id"): vol.All(vol.Coerce(int), vol.Range(min=1))}),
        ("clean_zone", {
            **{vol.Required(key): vol.Coerce(int) for key in ("x1","y1","x2","y2")},
            vol.Optional("map_id"): cv.string,
            vol.Optional("mode"): vol.In(["sweep", "mop", "both", "sweep_then_mop"]),
            vol.Optional("passes"): vol.In([1, 2]),
        }),
        ("set_water_level", {vol.Required("level"): vol.In(list(device.core.water_levels))}),
    ):
        if not hass.services.has_service(DOMAIN, action):
            async_register_platform_entity_service(
                hass, DOMAIN, action, entity_domain="vacuum", schema=schema, func="async_"+action
            )
    entity = JonrVacuum(device, config["name"], config["host"],
                        config["room_names"], config.get("target_area_m2"))
    if entry_id:
        entity._attr_unique_id = f"{entry_id}_jonr_control"
    async_add_entities([entity], True)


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
        self._station_timers = []
        self._floors = []
        self._pending_floor = None
        self._last_request = float("-inf")
        self._dnd = None

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        local = self.hass.data.setdefault("xcme_jonr_local", {})
        local[self._host] = self.entity_id
        self.async_on_remove(lambda: local.pop(self._host, None))
        self.async_on_remove(self._cancel_station_refresh)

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
                           "total_clean_time", "total_clean_area", "total_clean_count",
                           "station_status_raw", "station_error_raw", "raw_status")
                or key.endswith("_life") or key in ("water_level_raw", "consumable_types")
            }
            info = self.hass.data.get("xcme_jonr_maps", {}).get(self._host)
            self._attr_extra_state_attributes.update(self._telemetry.update(status, info, monotonic()))
            self._attr_extra_state_attributes["jonr_settings"] = read_settings(status, self._device.core)
            self._attr_extra_state_attributes["integration_version"] = VERSION
            if self._pending_floor and info and info[4] == self._pending_floor:
                self._pending_floor = None
            self._attr_extra_state_attributes.update(
                saved_maps=self._floors, pending_floor=self._pending_floor)
            self._dnd = xtl_parse_dnd(status.disturb_time_raw)
            self._attr_extra_state_attributes["quiet_hours"] = xtl_dnd_label(self._dnd)
            if info:
                self._attr_extra_state_attributes.update(
                    zone_bounds=info[1], room_ids={**info[2], **{k: v for k,v in self._telemetry.names.items() if k in info[2]}},
                    jonr_map_id=info[4])

    async def _read_floors(self):
        self._device.last_map_infos_file = None
        maps = await self.hass.async_add_executor_job(self._device.map_list)
        # A file reference is not a map ID. Resolve only its slot using
        # the authenticated connector's own account and device prefix.
        path = self._device.last_map_infos_file
        if path:
            cloud = self.hass.data.get("xcme_jonr_catalogs", {}).get(self._host)
            maps = await cloud.jonr_catalog(path.split("/")[-1]) if cloud else []
        return [{"id": m["id"], "name": m["name"] or f"Karte {m['id']}",
                 "active": bool(m["cur"])} for m in maps if m["id"] > 0]

    async def async_refresh_maps(self):
        async with self._lock:
            self._floors = []
            try:
                self._floors = await self._read_floors()
                if self._pending_floor and monotonic() - self._last_request > 60:
                    info = self.hass.data.get("xcme_jonr_maps", {}).get(self._host)
                    active = [str(m["id"]) for m in self._floors if m["active"]]
                    if info and info[0] > self._last_request and active == [info[4]]:
                        self._pending_floor = None
                        self._attr_extra_state_attributes["pending_floor"] = None
            except Exception as exc:
                raise HomeAssistantError("Kartenliste nicht verfügbar") from exc
            finally:
                self._attr_extra_state_attributes["saved_maps"] = self._floors
                self.async_write_ha_state()

    async def async_switch_floor(self, map_id, current):
        async with self._lock:
            maps = await self._read_floors()
            active = [str(m["id"]) for m in maps if m["active"]]
            if (active != [current] or self._map()[4] != current
                    or not any(m["id"] == map_id and not m["active"] for m in maps)):
                raise HomeAssistantError("Kartenliste oder aktive Karte nicht eindeutig")
            await self._run_map_command(partial(self._device.set_current_map, map_id))
            self._pending_floor = str(map_id)
            self._floors = []
        self.async_schedule_update_ha_state(True)

    async def async_start_mapping(self, mode, confirm_overwrite):
        if confirm_overwrite != "OVERWRITE":
            raise HomeAssistantError("Bestätigung fehlt")
        async with self._lock:
            await self._run_map_command(self._device.xtl_fast_building if mode == "quick"
                                        else self._device.xtl_clean_building)
            self._floors = []
        self.async_schedule_update_ha_state(True)

    async def _run_map_command(self, command):
        if self._pending_floor:
            raise HomeAssistantError("Warte auf die neue Karte")
        if monotonic() - self._last_request < 15:
            raise HomeAssistantError("Bitte auf die Rückmeldung des Roboters warten")
        status = await self.hass.async_add_executor_job(self._device.status)
        if status.raw_status not in (1, 9, 13, 16) or status.fault or status.station_error_raw:
            raise HomeAssistantError("Roboter oder Station nicht bereit")
        self._last_request = monotonic()
        try:
            await self.hass.async_add_executor_job(command)
        except Exception as exc:
            raise HomeAssistantError("Kartenbefehl nicht bestätigt") from exc

    async def async_clean_rooms(self, room_ids, mode, map_id, passes=None):
        await self._start_selection(room_ids, mode, map_id, passes)

    async def _start_selection(self, room_ids, mode, map_id, passes, zone=None):
        async with self._lock:
            info = self._map()
            if zone:
                l, t, r, b = info[1]
                x1, y1, x2, y2 = zone
                if map_id != info[4] or not (l <= x1 < x2 <= r and t <= y1 < y2 <= b):
                    raise HomeAssistantError("Karte oder Zone nicht mehr gültig")
            elif (not room_ids or len(set(room_ids)) != len(room_ids) or map_id != info[4]
                  or any(str(i) not in info[2] for i in room_ids)):
                raise HomeAssistantError("Karte oder Raumauswahl nicht mehr gültig")
            if monotonic() - self._last_request < 15:
                raise HomeAssistantError("Bitte auf die Rückmeldung des Roboters warten")
            self._last_request = monotonic()
            try:
                await self.hass.async_add_executor_job(
                    partial(self._device.start_rooms, room_ids, mode, passes, zone=zone))
            except Exception as exc:
                raise HomeAssistantError(f"JONR: {exc}") from exc
        self.async_schedule_update_ha_state(True)

    def _map(self):
        if (self._attr_extra_state_attributes or {}).get("raw_status") in (14, 19):
            raise HomeAssistantError("Kartierung noch nicht abgeschlossen")
        if self._pending_floor:
            raise HomeAssistantError("Warte auf die neue Karte")
        info = self.hass.data.get("xcme_jonr_maps", {}).get(self._host)
        if not info or monotonic() - info[0] > 120:
            raise HomeAssistantError("No current JONR map for this host")
        return info

    async def async_clean_room(self, room_id):
        if str(room_id) not in self._map()[2]:
            raise HomeAssistantError("Unknown room_id")
        await self._command(partial(self._device.clean_segments, [room_id]))

    async def async_clean_zone(self, x1, y1, x2, y2, map_id=None, mode=None, passes=None):
        if any(value is not None for value in (map_id, mode, passes)):
            if not mode or not map_id:
                raise HomeAssistantError("Modus und Karten-ID erforderlich")
            return await self._start_selection([], mode, map_id, passes, (x1,y1,x2,y2))
        left, top, right, bottom = self._map()[1]
        if not (left <= x1 < x2 <= right and top <= y1 < y2 <= bottom):
            raise HomeAssistantError("Invalid zone: check zone_bounds")
        await self._command(partial(self._device.start_zone_clean, [(x1,y1,x2,y2)]))

    async def async_start_station(self, cycle):
        await self._command(partial(start_cycle, self._device, cycle))
        self._refresh_station()

    async def async_stop_station(self, cycle):
        await self._command(partial(stop_cycle, self._device, cycle))
        self._refresh_station()

    def _cancel_station_refresh(self):
        for timer in self._station_timers:
            timer.cancel()
        self._station_timers.clear()

    def _refresh_station(self):
        # The device can acknowledge before its station status changes.
        def refresh():
            if self.hass:
                self.async_schedule_update_ha_state(True)

        self._cancel_station_refresh()
        for delay in (2, 8):
            self._station_timers.append(self.hass.loop.call_later(delay, refresh))

    async def async_set_quiet_hours(self, start, end):
        if start == end or not xtl_dnd_label(self._dnd):
            raise HomeAssistantError("Ruhezeit fehlt oder Anfang und Ende sind gleich")
        sh, sm = map(int, start.split(":"))
        eh, em = map(int, end.split(":"))
        payload = xtl_dnd_merged(self._dnd, start_hour=sh, start_min=sm, end_hour=eh, end_min=em)
        await self._command(partial(self._device.xtl_send_dnd_time, [payload]))

    async def async_reset_consumable(self, consumable):
        attrs = self._attr_extra_state_attributes or {}
        if not self.available or consumable not in (attrs.get("consumable_types") or ()):
            raise HomeAssistantError("Verbrauchsmaterial nicht verfügbar")
        await self._command(partial(self._device.reset_consumable, consumable))

    async def async_configure_robot(self, setting, value):
        try:
            command = setting_command(self._device, setting, value)
        except ValueError as exc:
            raise HomeAssistantError(str(exc)) from exc
        await self._command(command)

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
        await self._command(partial(stop_actions, self._device))
        self._refresh_station()

    async def async_return_to_base(self, **kwargs):
        await self._command(self._device.return_home)

    async def async_locate(self, **kwargs):
        await self._command(self._device.locate)
