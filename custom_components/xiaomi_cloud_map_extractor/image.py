from datetime import datetime
import logging
from typing import Self, Any

from homeassistant.components.image import ImageEntity, ImageEntityDescription, DOMAIN
from homeassistant.core import HomeAssistant
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .config_flow import XiaomiCloudMapExtractorConfigEntry
from .const import CONTENT_TYPE
from .coordinator import XiaomiCloudMapExtractorDataUpdateCoordinator
from .entity import XiaomiCloudMapExtractorEntity
from .connector.model import XiaomiCloudMapExtractorConnectorStatus

_LOGGER = logging.getLogger(__name__)
KEY = "live_map"


async def async_setup_entry(
        hass: HomeAssistant,
        config_entry: XiaomiCloudMapExtractorConfigEntry,
        async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator = config_entry.runtime_data.coordinator
    live = XiaomiCloudMapExtractorImageEntity(hass, coordinator, config_entry)
    entities = [live]
    if hasattr(getattr(coordinator.data, "map_data", None), "_jonr_limit_report"):
        entities.append(JonrEditorImage(hass, coordinator, config_entry, live))
    async_add_entities(entities)


class XiaomiCloudMapExtractorImageEntity(XiaomiCloudMapExtractorEntity, ImageEntity):

    def __init__(
        self: Self,
        hass: HomeAssistant,
        coordinator: XiaomiCloudMapExtractorDataUpdateCoordinator,
        config_entry: XiaomiCloudMapExtractorConfigEntry,
    ) -> None:
        XiaomiCloudMapExtractorEntity.__init__(
            self, coordinator, config_entry, DOMAIN, KEY
        )
        ImageEntity.__init__(self, hass)
        self.content_type = CONTENT_TYPE
        self.entity_description = ImageEntityDescription(key=KEY, translation_key=KEY)

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        host = self.coordinator.connector.map_host
        self.async_on_remove(async_dispatcher_connect(
            self.hass, f"xcme_styles_{host}", self._refresh_styles
        ))
        await self._refresh_styles()

    async def _refresh_styles(self):
        data = self._data()
        if data and hasattr(data.map_data, "_jonr_mask"):
            await self.coordinator._label_map(data)
            self.async_write_ha_state()

    def image(self: Self) -> bytes | None:
        data = self._data()
        if data is None:
            return None
        # Interactive labels belong to the card, not the underlying PNG.
        return getattr(data.map_data, "_jonr_restricted_png",
                       getattr(data.map_data, "_jonr_clean_png", data.map_image))

    @property
    def image_last_updated(self: Self) -> datetime | None:
        data = self._data()
        if data is None:
            return None
        return data.last_real_update_timestamp

    @property
    def extra_state_attributes(self: Self) -> dict[str, Any]:
        attrs = super().extra_state_attributes
        data = self._data()
        expires = self.coordinator.connector.session_expiration
        attrs["cloud_session_expires"] = expires.isoformat() if expires else None
        attrs["cloud_status"] = data.status.name.lower() if data and data.status else "unknown"
        attrs["map_stale"] = not data or data.status != XiaomiCloudMapExtractorConnectorStatus.OK
        if self.coordinator.position_history:
            attrs["jonr_position_history"] = dict(self.coordinator.position_history)
        if (map_data := self._map_data()) is not None:
            attrs["calibration_points"] = map_data.calibration()
            attrs["rooms"] = {k: v.as_dict() for k, v in (map_data.rooms or {}).items()}
            if hasattr(map_data, "_jonr_limit_report"):
                attrs["jonr_limits"] = map_data._jonr_limit_report
            if hasattr(map_data, "_jonr_points"):
                attrs["trace_points"] = map_data.path.point_length if map_data.path else 0
                attrs["room_points"] = map_data._jonr_points
                attrs["dock_point"] = getattr(map_data, "_jonr_dock_point", None)
                attrs["robot_point"] = getattr(map_data, "_jonr_robot_point", None)
                attrs.update({k:v for k,v in getattr(map_data, "_jonr_positions", {}).items()
                              if not k.startswith("_")})
                attrs["zone_frame"] = getattr(map_data, "_jonr_zone_frame", None)
                attrs["jonr_control"] = self.hass.data.get("xcme_jonr_local", {}).get(
                    self.coordinator.connector.map_host
                )
                attrs["jonr_map_id"] = map_data.additional_parameters.get("jonr_map_id")
                attrs["jonr_room"] = map_data.additional_parameters.get("jonr_room")
        return attrs


class JonrEditorImage(XiaomiCloudMapExtractorImageEntity):
    """Unmarked background, separate from the live map with restrictions."""

    def __init__(self, hass, coordinator, entry, live):
        super().__init__(hass, coordinator, entry)
        self._live = live
        self._attr_unique_id += "_editor"
        self._attr_name = "JONR Editor"
        self.entity_description = ImageEntityDescription(key="jonr_editor")

    async def _refresh_styles(self):
        self.async_write_ha_state()

    @property
    def extra_state_attributes(self):
        data = self._map_data()
        return {"jonr_editor_for": self._live.entity_id,
                "editor_map_id": data.additional_parameters.get("jonr_map_id") if data else None}

    def image(self):
        return getattr(self._map_data(), "_jonr_clean_png", None)
