from __future__ import annotations

import json
import voluptuous as vol
from homeassistant.helpers import config_validation as cv
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
    DOMAIN,
)
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.typing import StateType
from vacuum_map_parser_base.map_data import MapData

from .connector.utils.list_operations import as_list_of_dict, len_len
from .coordinator import XiaomiCloudMapExtractorDataUpdateCoordinator
from .entity import XiaomiCloudMapExtractorEntity
from .types import XiaomiCloudMapExtractorConfigEntry


@dataclass(frozen=True, kw_only=True)
class XiaomiCloudMapExtractorSensorEntityDescription(SensorEntityDescription):
    value_fn: Callable[[MapData], StateType]
    attributes_fn: Callable[[MapData], dict[str, Any]] = lambda _: {}


PLATFORM_SCHEMA = cv.PLATFORM_SCHEMA.extend({vol.Required("source"): cv.entity_id})


async def async_setup_platform(hass, config, async_add_entities, discovery_info=None):
    """Expose the MIoT or local vacuum's measurements without extra polling."""
    source = cv.entity_id(config["source"])
    if not source.startswith("vacuum."):
        raise ValueError("JONR source must be a vacuum entity")
    async_add_entities([
        JonrMeasurement(source, label, unit, keys)
        for label, unit, keys in (
            ("Battery", "%", ("battery_level", "battery", "robotic_vacuum.battery")),
            ("Clean area", "m²", ("clean_area", "robotic_vacuum.clean_area")),
            ("Clean time", "s", ("clean_time", "robotic_vacuum.clean_time")),
        )
    ])


class JonrMeasurement(SensorEntity):
    _attr_should_poll = False

    def __init__(self, source, label, unit, keys):
        self._source = source
        self._keys = keys
        self._attr_name = f"JONR {label}"
        self._attr_unique_id = f"{source}_{keys[0]}"
        self._attr_native_unit_of_measurement = unit
        self._attr_device_class = {"%": "battery", "s": "duration", "m²": "area"}[unit]

    async def async_added_to_hass(self):
        from homeassistant.helpers.event import async_track_state_change_event

        async def changed(event):
            self._read()
            self.async_write_ha_state()

        self.async_on_remove(async_track_state_change_event(self.hass, [self._source], changed))
        self._read()

    def _read(self):
        state = self.hass.states.get(self._source)
        attrs = state.attributes if state and state.state not in ("unknown", "unavailable") else {}
        self._attr_native_value = next((attrs[k] for k in self._keys
                                        if isinstance(attrs.get(k), (int, float))), None)
        self._attr_available = self._attr_native_value is not None


SENSOR_TYPES: tuple[XiaomiCloudMapExtractorSensorEntityDescription, ...] = (
    XiaomiCloudMapExtractorSensorEntityDescription(
        key="no_go_areas",
        translation_key="no_go_areas",
        suggested_display_precision=0,
        value_fn=lambda map_data: len(map_data.no_go_areas or []),
        attributes_fn=lambda map_data: {"areas": as_list_of_dict(map_data.no_go_areas)},
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        entity_registry_visible_default=False,
    ),
    XiaomiCloudMapExtractorSensorEntityDescription(
        key="charger_position",
        translation_key="charger_position",
        value_fn=lambda map_data: json.dumps(map_data.charger.as_dict()) if map_data.charger else None,
        attributes_fn=lambda map_data: map_data.charger.as_dict() if map_data.charger else {},
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        entity_registry_visible_default=False,
    ),
    XiaomiCloudMapExtractorSensorEntityDescription(
        key="vacuum_position",
        translation_key="vacuum_position",
        value_fn=lambda map_data: json.dumps(map_data.vacuum_position.as_dict()) if map_data.vacuum_position else None,
        attributes_fn=lambda map_data: map_data.vacuum_position.as_dict() if map_data.vacuum_position else {},
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        entity_registry_visible_default=False,
    ),
    XiaomiCloudMapExtractorSensorEntityDescription(
        key="vacuum_room_id",
        translation_key="vacuum_room_id",
        value_fn=lambda map_data: map_data.vacuum_room,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        entity_registry_visible_default=False,
    ),
    XiaomiCloudMapExtractorSensorEntityDescription(
        key="vacuum_room_name",
        translation_key="vacuum_room_name",
        value_fn=lambda map_data: map_data.vacuum_room_name,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        entity_registry_visible_default=False,
    ),
    XiaomiCloudMapExtractorSensorEntityDescription(
        key="no_carpet_areas",
        translation_key="no_carpet_areas",
        suggested_display_precision=0,
        value_fn=lambda map_data: len(map_data.no_carpet_areas or []),
        attributes_fn=lambda map_data: {"areas": as_list_of_dict(map_data.no_carpet_areas)},
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        entity_registry_visible_default=False,
    ),
    XiaomiCloudMapExtractorSensorEntityDescription(
        key="no_mopping_areas",
        translation_key="no_mopping_areas",
        suggested_display_precision=0,
        value_fn=lambda map_data: len(map_data.no_mopping_areas or []),
        attributes_fn=lambda map_data: {"areas": as_list_of_dict(map_data.no_mopping_areas)},
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        entity_registry_visible_default=False,
    ),
    XiaomiCloudMapExtractorSensorEntityDescription(
        key="cleaned_rooms_ids",
        translation_key="cleaned_rooms_ids",
        suggested_display_precision=0,
        value_fn=lambda map_data: len(map_data.cleaned_rooms or []),
        attributes_fn=lambda map_data: {"rooms_ids": as_list_of_dict(map_data.cleaned_rooms)},
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        entity_registry_visible_default=False,
    ),
    XiaomiCloudMapExtractorSensorEntityDescription(
        key="goto_position",
        translation_key="goto_position",
        value_fn=lambda map_data: json.dumps(map_data.goto.as_dict()) if map_data.goto else None,
        attributes_fn=lambda map_data: map_data.goto.as_dict() if map_data.goto else {},
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        entity_registry_visible_default=False,
    ),
    XiaomiCloudMapExtractorSensorEntityDescription(
        key="goto_path",
        translation_key="goto_path",
        suggested_display_precision=0,
        value_fn=lambda map_data: len_len(map_data.goto_path and map_data.goto_path.path or []),
        attributes_fn=lambda map_data: map_data.goto_path.as_dict() if map_data.goto_path else {},
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        entity_registry_visible_default=False,
    ),
    XiaomiCloudMapExtractorSensorEntityDescription(
        key="goto_predicted_path",
        translation_key="goto_predicted_path",
        suggested_display_precision=0,
        value_fn=lambda map_data: len_len(map_data.predicted_path and map_data.predicted_path or []),
        attributes_fn=lambda map_data: map_data.predicted_path.as_dict() if map_data.predicted_path else {},
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        entity_registry_visible_default=False,
    ),
    XiaomiCloudMapExtractorSensorEntityDescription(
        key="mop_path",
        translation_key="mop_path",
        suggested_display_precision=0,
        value_fn=lambda map_data: len_len(map_data.mop_path and map_data.mop_path.path or []),
        attributes_fn=lambda map_data: map_data.mop_path.as_dict() if map_data.mop_path else {},
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        entity_registry_visible_default=False,
    ),
    XiaomiCloudMapExtractorSensorEntityDescription(
        key="path",
        translation_key="path",
        suggested_display_precision=0,
        value_fn=lambda map_data: len_len(map_data.path and map_data.path.path or []),
        attributes_fn=lambda map_data: map_data.path.as_dict() if map_data.path else {},
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        entity_registry_visible_default=False,
    ),
    XiaomiCloudMapExtractorSensorEntityDescription(
        key="obstacles",
        translation_key="obstacles",
        suggested_display_precision=0,
        value_fn=lambda map_data: len(map_data.obstacles or []),
        attributes_fn=lambda map_data: {"obstacles": as_list_of_dict(map_data.obstacles)},
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        entity_registry_visible_default=False,
    ),
    XiaomiCloudMapExtractorSensorEntityDescription(
        key="ignored_obstacles",
        translation_key="ignored_obstacles",
        suggested_display_precision=0,
        value_fn=lambda map_data: len(map_data.ignored_obstacles or []),
        attributes_fn=lambda map_data: {"obstacles": as_list_of_dict(map_data.ignored_obstacles)},
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        entity_registry_visible_default=False,
    ),
    XiaomiCloudMapExtractorSensorEntityDescription(
        key="obstacles_with_photo",
        translation_key="obstacles_with_photo",
        suggested_display_precision=0,
        value_fn=lambda map_data: len(map_data.obstacles_with_photo or []),
        attributes_fn=lambda map_data: {"obstacles": as_list_of_dict(map_data.obstacles_with_photo)},
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        entity_registry_visible_default=False,
    ),
    XiaomiCloudMapExtractorSensorEntityDescription(
        key="ignored_obstacles_with_photo",
        translation_key="ignored_obstacles_with_photo",
        suggested_display_precision=0,
        value_fn=lambda map_data: len(map_data.ignored_obstacles_with_photo or []),
        attributes_fn=lambda map_data: {"obstacles": as_list_of_dict(map_data.ignored_obstacles_with_photo)},
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        entity_registry_visible_default=False,
    ),
    XiaomiCloudMapExtractorSensorEntityDescription(
        key="walls",
        translation_key="walls",
        suggested_display_precision=0,
        value_fn=lambda map_data: len(map_data.walls or []),
        attributes_fn=lambda map_data: {"walls": as_list_of_dict(map_data.walls)},
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        entity_registry_visible_default=False,
    ),
    XiaomiCloudMapExtractorSensorEntityDescription(
        key="zones",
        translation_key="zones",
        suggested_display_precision=0,
        value_fn=lambda map_data: len(map_data.zones or []),
        attributes_fn=lambda map_data: {"zones": as_list_of_dict(map_data.zones)},
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        entity_registry_visible_default=False,
    ),
    XiaomiCloudMapExtractorSensorEntityDescription(
        key="map_name",
        translation_key="map_name",
        value_fn=lambda map_data: map_data.map_name,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        entity_registry_visible_default=False,
    ),
    XiaomiCloudMapExtractorSensorEntityDescription(
        key="rooms",
        translation_key="rooms",
        suggested_display_precision=0,
        value_fn=lambda map_data: len(map_data.rooms or {}),
        attributes_fn=lambda map_data: {k: v.as_dict() for k, v in (map_data.rooms or {}).items()},
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        entity_registry_visible_default=False,
    ),
)


async def async_setup_entry(
        hass: HomeAssistant,
        config_entry: XiaomiCloudMapExtractorConfigEntry,
        async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator = config_entry.runtime_data.coordinator

    async_add_entities(
        XiaomiCloudMapExtractorSensorEntity(coordinator, config_entry, description)
        for description in SENSOR_TYPES
    )


class XiaomiCloudMapExtractorSensorEntity(XiaomiCloudMapExtractorEntity, SensorEntity):
    entity_description: XiaomiCloudMapExtractorSensorEntityDescription

    def __init__(
            self,
            coordinator: XiaomiCloudMapExtractorDataUpdateCoordinator,
            config_entry: XiaomiCloudMapExtractorConfigEntry,
            description: XiaomiCloudMapExtractorSensorEntityDescription,
    ) -> None:
        super().__init__(coordinator, config_entry, DOMAIN, description.key)

        self.entity_description = description

    @property
    def native_value(self) -> StateType:
        if (map_data := self._map_data()) is None:
            return None
        return self.entity_description.value_fn(map_data)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        attrs = super().extra_state_attributes
        if (map_data := self._map_data()) is None:
            return attrs
        return {**attrs, **self.entity_description.attributes_fn(map_data)}
