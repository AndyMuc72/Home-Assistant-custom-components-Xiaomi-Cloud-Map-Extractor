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
from .jonr.goto import Trip, distance
from .jonr.stop import stop_actions, start_cycle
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
        ("start_station", {vol.Required("cycle"): vol.In(["empty", "dry", "wash"])}),
        ("set_quiet_hours", {vol.Required(k): vol.Match(r"^(?:[01][0-9]|2[0-3]):[0-5][0-9]$")
                             for k in ("start", "end")}),
        ("configure_robot", {vol.Required("setting"): vol.In(list(SETTINGS)),
                             vol.Required("value"): vol.Coerce(str)}),
        ("goto_point", {vol.Required("map_id"): cv.string,
                        vol.Required("x"): int, vol.Required("y"): int}),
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
        self._last_request = float("-inf")
        self._trip_task = None
        self._dnd = None
        self._trip_message = None

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        local = self.hass.data.setdefault("xcme_jonr_local", {})
        local[self._host] = self.entity_id
        self.async_on_remove(lambda: local.pop(self._host, None))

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
            self._attr_extra_state_attributes["jonr_settings"] = read_settings(status, self._device.core)
            self._attr_extra_state_attributes["integration_version"] = VERSION
            self._dnd = xtl_parse_dnd(status.disturb_time_raw)
            self._attr_extra_state_attributes["quiet_hours"] = xtl_dnd_label(self._dnd)
            self._attr_extra_state_attributes.update(goto_supported=True, goto_message=self._trip_message,
                                                     goto_active=self._trip_task is not None)
            if info:
                self._attr_extra_state_attributes.update(
                    zone_bounds=info[1], room_ids={**info[2], **{k: v for k,v in self._telemetry.names.items() if k in info[2]}},
                    jonr_map_id=info[4])

    async def async_goto_point(self, x, y, map_id):
        info = self.hass.data.get("xcme_jonr_maps", {}).get(self._host) or ()
        if len(info) < 7 or info[4] != map_id or map_id in ("", "None"):
            raise HomeAssistantError("Keine passende Live-Karte")
        coordinator = info[6]
        async with self._lock:
            active = self.hass.data.setdefault("xcme_goto", {})
            if self._host in active or monotonic() - self._last_request < 15:
                raise HomeAssistantError("Auftrag läuft bereits")
            self._last_request = monotonic()
            trip = Trip(self._device, (x,y), map_id)
            active[self._host] = trip
            self._trip_cancel = asyncio.Event()
            self._trip_message = "GoTo: Warte auf aktuelle Position"
            self._trip_task = self.hass.async_create_background_task(
                self._watch_trip(trip, coordinator), "JONR GoTo")
        self.async_schedule_update_ha_state(True)

    async def _watch_trip(self, trip, coordinator):
        run = self.hass.async_add_executor_job
        try:
            # A sleeping robot may omit its position on the first refresh.
            # Never substitute a display-only cached marker for telemetry.
            for attempt in range(3):
                if self._trip_cancel.is_set():
                    self._trip_message = "GoTo abgebrochen"
                    return
                coordinator.connector.force_refresh()
                async with asyncio.timeout(8):
                    await coordinator.async_refresh()
                info = self.hass.data["xcme_jonr_maps"].get(self._host)
                if not info or info[4] != trip.map_id:
                    raise ValueError("Karte gewechselt")
                try:
                    if not coordinator.last_update_success or info[0] < self._last_request:
                        raise ValueError("Keine neue Karte von Xiaomi")
                    distance(info, trip.target, trip.map_id, monotonic())
                    break
                except ValueError as exc:
                    if attempt == 2:
                        raise ValueError(f"{exc}. Roboter aufwecken und erneut starten.") from exc
                    try:
                        await asyncio.wait_for(self._trip_cancel.wait(), 2)
                    except TimeoutError:
                        pass
            async with self._lock:
                if self._trip_cancel.is_set():
                    self._trip_message = "GoTo abgebrochen"
                    return
                await run(trip.begin, self._map())
            self._trip_message = "GoTo: Zonenfahrt"
            self.async_schedule_update_ha_state(True)
            refresh = self.hass.async_create_task(coordinator.async_refresh())
            while not self._trip_cancel.is_set():
                try:
                    await asyncio.wait_for(self._trip_cancel.wait(), 2)
                    self._trip_message = "GoTo abgebrochen"
                    break
                except TimeoutError:
                    pass
                async with self._lock:
                    info = self.hass.data["xcme_jonr_maps"].get(self._host)
                    if info and monotonic() - info[0] > 5 and refresh.done():
                        refresh = self.hass.async_create_task(coordinator.async_refresh())
                    reason = await run(trip.check, info)
                if reason:
                    self._trip_message = "GoTo: " + reason
                    break
            else:
                self._trip_message = "GoTo abgebrochen"
        except ValueError as exc:
            self._trip_message = f"GoTo: {exc}"
        except Exception:
            self._trip_message = "GoTo: Verbindungsfehler, Roboter prüfen"
        finally:
            async with self._lock:
                try:
                    await run(trip.finish)
                except Exception:
                    self._trip_message = "GoTo: Stopp oder Einstellungen nicht bestätigt, Roboter prüfen"
                finally:
                    self.hass.data["xcme_goto"].pop(self._host, None)
                    self._trip_task = None
            self.async_schedule_update_ha_state(True)

    async def async_will_remove_from_hass(self):
        if self._trip_task:
            self._trip_cancel.set()
            await self._trip_task
        await super().async_will_remove_from_hass()

    async def async_clean_rooms(self, room_ids, mode, map_id, passes=None):
        await self._start_selection(room_ids, mode, map_id, passes)

    async def _start_selection(self, room_ids, mode, map_id, passes, zone=None):
        async with self._lock:
            if self._trip_task:
                raise HomeAssistantError("GoTo zuerst stoppen")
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

    async def async_set_quiet_hours(self, start, end):
        if start == end or not xtl_dnd_label(self._dnd):
            raise HomeAssistantError("Ruhezeit fehlt oder Anfang und Ende sind gleich")
        sh, sm = map(int, start.split(":"))
        eh, em = map(int, end.split(":"))
        payload = xtl_dnd_merged(self._dnd, start_hour=sh, start_min=sm, end_hour=eh, end_min=em)
        await self._command(partial(self._device.xtl_send_dnd_time, [payload]))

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
            if self._trip_task:
                raise HomeAssistantError("GoTo zuerst stoppen")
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
        stop_robot = True
        if self._trip_task:
            self._trip_cancel.set()
            await self._trip_task
            # Trip.finish already handles the robot unless its stop failed.
            stop_robot = "prüfen" in (self._trip_message or "")
        await self._command(partial(stop_actions, self._device, stop_robot))

    async def async_return_to_base(self, **kwargs):
        await self._command(self._device.return_home)

    async def async_locate(self, **kwargs):
        await self._command(self._device.locate)
