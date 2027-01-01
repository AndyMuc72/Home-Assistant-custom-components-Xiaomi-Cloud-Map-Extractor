import logging
from datetime import datetime
from .jonr.labels import annotate
from .jonr.positions import display_positions, remember_position
from datetime import timedelta
from time import monotonic
from typing import Self

from homeassistant.core import HomeAssistant
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .connector import XiaomiCloudMapExtractorConnector
from .connector.model import XiaomiCloudMapExtractorData
from .connector.utils.exceptions import (
    XiaomiCloudMapExtractorException,
    FailedLoginException,
    TwoFactorAuthRequiredException,
    InvalidDeviceTokenException,
    InvalidCredentialsException,
    CaptchaRequiredException,
    DeviceNotFoundException,
)
from .const import DOMAIN, DEFAULT_UPDATE_INTERVAL

_LOGGER = logging.getLogger(__name__)


class XiaomiCloudMapExtractorDataUpdateCoordinator(DataUpdateCoordinator[XiaomiCloudMapExtractorData]):

    def __init__(
            self: Self,
            hass: HomeAssistant,
            connector: XiaomiCloudMapExtractorConnector,
    ) -> None:
        self.connector = connector
        self._source = None
        self._sources = ()
        self._label_key = None
        self._position_cache = {}
        self.position_history = {}
        self._position_seen = None
        self._stop_tracking = None
        super().__init__(hass, _LOGGER, name=DOMAIN, update_interval=DEFAULT_UPDATE_INTERVAL,
                         update_method=self.update_data)

    async def update_data(self: Self) -> XiaomiCloudMapExtractorData:
        try:
            if self._moving() and self.is_auto_updating():
                self.connector.force_refresh()
            result = await self.connector.get_data()
            if result.map_data and "jonr_bounds" in result.map_data.additional_parameters:
                self._jonr_update(result.map_data.additional_parameters)
                await self._label_map(result)
            return result
        except (
                FailedLoginException,
                InvalidCredentialsException,
                InvalidDeviceTokenException,
                TwoFactorAuthRequiredException,
                CaptchaRequiredException,
                DeviceNotFoundException,
        ) as err:
            _LOGGER.warning("Xiaomi authentication required: %s", type(err).__name__)
            raise ConfigEntryAuthFailed(type(err).__name__) from None
        except XiaomiCloudMapExtractorException as err:
            _LOGGER.error(err)
            raise UpdateFailed(err) from err

    async def _label_map(self, result):
        data = result.map_data
        if not hasattr(data, "_jonr_mask"):
            return
        options, names = self.hass.data.get("xcme_jonr_labels", {}).get(
            self.connector.map_host, ({"interactive": True}, {})
        )
        state = self.hass.states.get(self._source) if self._source else None
        if not state or state.state in ("unknown", "unavailable", "idle"):
            local = self.hass.data.get("xcme_jonr_local", {}).get(self.connector.map_host)
            state = (self.hass.states.get(local) if local else None) or state
        if self._moving():
            state = next(s for s in (self.hass.states.get(key) for key in self._sources)
                         if s and s.state in ("cleaning", "returning"))
        cleaning = bool(state and state.state == "cleaning")
        docked = bool(state and state.state == "docked")
        sleeping = bool(state and str(state.attributes.get("raw_status")) == "16")
        positions = display_positions(data, self._position_cache, self._map_received, sleeping)
        if getattr(result.status, "name", None) == "OK" and self._position_seen != self._map_received:
            self._position_seen = self._map_received
            if data.additional_parameters.get("jonr_rooms"):
                remember_position(self.position_history, data.additional_parameters.get("jonr_map_id"),
                                  positions, datetime.now().astimezone().isoformat(timespec="seconds"))
        data._jonr_positions = positions
        styles = self.hass.data.get("xcme_room_styles", {}).get(self.connector.map_host, {}).get(
            data.additional_parameters.get("jonr_map_id"), {})
        names = {**names, **{int(k): v["name"] for k, v in styles.items() if v.get("name")}}
        options = {**options, "room_colors": {int(k): v["color"] for k, v in styles.items() if v.get("color")}}
        key = (data, options, names, cleaning, docked, positions)
        if self._label_key and self._label_key[0] is data and key[1:] == self._label_key[1:]:
            return
        try:
            png = await self.hass.async_add_executor_job(annotate, data, options, names, cleaning, docked)
        except Exception:
            _LOGGER.exception("JONR room labels unavailable")
            return
        if not self._label_key or self._label_key[1:] != key[1:]:
            result.last_real_update_timestamp = datetime.now()
        result.map_image = png
        self._label_key = key

    async def force_update_data(self) -> None:
        self.connector.force_refresh()
        await self.async_request_refresh()

    def _moving(self):
        return any(state and state.state in ("cleaning", "returning")
                   for state in (self.hass.states.get(key) for key in self._sources))

    def _jonr_update(self, params):
        host = self.connector.map_host
        if not host:
            return
        if getattr(self, "_last_params", None) is not params:
            self._last_params = params
            self._map_received = monotonic()
        self.hass.data.setdefault("xcme_jonr_maps", {})[host] = (
            self._map_received, params["jonr_bounds"], params["jonr_rooms"], params.get("jonr_room"),
            params.get("jonr_map_id")
        )
        self.hass.data.setdefault("xcme_wall_maps", {})[host] = self
        if not hasattr(self, "_normal_interval"):
            self._normal_interval = self.update_interval
        mac = (self.connector.map_mac or "").replace(":", "").replace("-", "").lower()
        source = self.hass.data.get("xcme_jonr_sources", {}).get(host)
        if not source:
            source = self.hass.data.get("xcme_jonr_local", {}).get(host)
        if not source and len(mac) == 12:
            source = f"vacuum.xtl_xm2216_{mac[-4:]}_robot_cleaner"
        local = self.hass.data.get("xcme_jonr_local", {}).get(host)
        sources = tuple(dict.fromkeys(key for key in (source, local) if key))
        if sources != self._sources:
            if self._stop_tracking:
                self._stop_tracking()
            self._source = source
            self._sources = sources
            self._stop_tracking = async_track_state_change_event(
                self.hass, list(sources), self._activity_changed
            ) if sources else None
        state = self.hass.states.get(source) if source else None
        seconds = {"cleaning": 3, "returning": 3, "paused": 10, "docked": 60, "idle": 60}
        self.update_interval = (timedelta(seconds=seconds[state.state])
                                if state and state.state in seconds else self._normal_interval)
        if self._moving():
            self.update_interval = timedelta(seconds=3)

    async def set_auto_updating(self, updating: bool) -> None:
        self.connector.set_auto_updating(updating)

    async def _activity_changed(self, event):
        old = event.data.get("old_state")
        new = event.data.get("new_state")
        if new and (not old or old.state != new.state) and self.is_auto_updating():
            await self.async_request_refresh()

    async def async_shutdown(self):
        maps = self.hass.data.get("xcme_wall_maps", {})
        if maps.get(self.connector.map_host) is self:
            maps.pop(self.connector.map_host)
        if self._stop_tracking:
            self._stop_tracking()
            self._stop_tracking = None
        await super().async_shutdown()

    def is_auto_updating(self) -> bool:
        return self.connector.is_auto_updating()
