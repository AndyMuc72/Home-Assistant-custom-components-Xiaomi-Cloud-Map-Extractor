from __future__ import annotations

import logging

from aiohttp import ClientSession
from homeassistant.const import (
    CONF_HOST,
    CONF_TOKEN,
    CONF_MAC,
    CONF_USERNAME,
    CONF_PASSWORD,
    CONF_MODEL,
    CONF_DEVICE_ID
)
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.aiohttp_client import async_create_clientsession
from vacuum_map_parser_base.config.color import ColorsPalette, SupportedColor
from vacuum_map_parser_base.config.drawable import Drawable
from vacuum_map_parser_base.config.image_config import ImageConfig, TrimConfig
from vacuum_map_parser_base.config.size import Sizes, Size

from .connector import XiaomiCloudMapExtractorConnector
from .connector.model import XiaomiCloudMapExtractorConnectorConfiguration
from .connector.vacuums.base.model import VacuumApi
from .const import (
    CONF_SERVER,
    CONF_USED_MAP_API,
    PLATFORMS,
    CONF_SIZES,
    CONF_COLORS,
    CONF_DRAWABLES,
    CONF_IMAGE_CONFIG,
    CONF_IMAGE_CONFIG_SCALE,
    CONF_IMAGE_CONFIG_ROTATE,
    CONF_IMAGE_CONFIG_TRIM_LEFT,
    CONF_IMAGE_CONFIG_TRIM_RIGHT,
    CONF_IMAGE_CONFIG_TRIM_TOP,
    CONF_IMAGE_CONFIG_TRIM_BOTTOM,
    CONF_ROOM_COLORS
)
from .coordinator import XiaomiCloudMapExtractorDataUpdateCoordinator
from .store import restore_connector_config, save_connector_config
from .types import XiaomiCloudMapExtractorConfigEntry, XiaomiCloudMapExtractorRuntimeData

_LOGGER = logging.getLogger(__name__)


async def async_setup(hass, config):
    # YAML platforms may start after config entries. Reserve their hosts first.
    hass.data["xcme_manual_hosts"] = {
        item.get(CONF_HOST)
        for key, entries in config.items() if key.split(" ")[0] == "vacuum"
        for item in (entries if isinstance(entries, list) else [entries])
        if isinstance(item, dict) and item.get("platform") == "xiaomi_cloud_map_extractor"
    }
    return True


def _platforms(hass, entry):
    if (entry.data.get(CONF_MODEL) == "xtl.vacuum.xm2216"
            and entry.data.get(CONF_HOST)
            and entry.data[CONF_HOST] not in hass.data.get("xcme_manual_hosts", set())
            and entry.data.get(CONF_TOKEN)):
        from homeassistant.const import Platform
        return [*PLATFORMS, Platform.VACUUM]
    return PLATFORMS


async def async_setup_entry(hass: HomeAssistant, entry: XiaomiCloudMapExtractorConfigEntry) -> bool:
    used_api = VacuumApi(entry.data[CONF_USED_MAP_API])
    detected_api = VacuumApi.detect(entry.data[CONF_MODEL])
    if used_api == VacuumApi.UNSUPPORTED and detected_api != VacuumApi.UNSUPPORTED:
        entry_data = dict(entry.data)
        entry_data[CONF_USED_MAP_API] = detected_api.value
        hass.config_entries.async_update_entry(entry, data=entry_data)
        _LOGGER.info("Updated map API for %s to %s", entry.data[CONF_MODEL], detected_api.value)

    xcme_configuration = to_configuration(entry)

    def session_creator() -> ClientSession:
        return async_create_clientsession(hass)

    connector_config = await restore_connector_config(hass, xcme_configuration.mac)
    xcme_connector = XiaomiCloudMapExtractorConnector(session_creator, xcme_configuration, connector_config)
    async def persist_session(config):
        await save_connector_config(hass, xcme_configuration.mac, config)

    xcme_connector.on_session_renewed = persist_session
    xcme_update_coordinator = XiaomiCloudMapExtractorDataUpdateCoordinator(hass, xcme_connector)
    await xcme_update_coordinator.async_config_entry_first_refresh()
    catalogs = hass.data.setdefault("xcme_jonr_catalogs", {})
    host = xcme_connector.map_host
    catalogs[host] = xcme_connector
    entry.async_on_unload(lambda: catalogs.pop(host, None))
    entry.runtime_data = XiaomiCloudMapExtractorRuntimeData(xcme_update_coordinator)
    await hass.config_entries.async_forward_entry_setups(entry, _platforms(hass, entry))

    entry.async_on_unload(entry.add_update_listener(async_reload_entry))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: XiaomiCloudMapExtractorConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, _platforms(hass, entry))


async def async_reload_entry(hass: HomeAssistant, entry: XiaomiCloudMapExtractorConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


def to_configuration(entry: XiaomiCloudMapExtractorConfigEntry) -> XiaomiCloudMapExtractorConnectorConfiguration:
    host = entry.data[CONF_HOST]
    token = entry.data[CONF_TOKEN]
    device_id = entry.data[CONF_DEVICE_ID]
    if device_id is None:
        raise ConfigEntryAuthFailed()
    model = entry.data[CONF_MODEL]
    mac = entry.data[CONF_MAC]
    username = entry.data[CONF_USERNAME]
    password = entry.data[CONF_PASSWORD]
    server = entry.data[CONF_SERVER]
    used_api = VacuumApi(entry.data[CONF_USED_MAP_API])

    scale = entry.options[CONF_IMAGE_CONFIG][CONF_IMAGE_CONFIG_SCALE]
    rotate = entry.options[CONF_IMAGE_CONFIG][CONF_IMAGE_CONFIG_ROTATE]
    trim_left = entry.options[CONF_IMAGE_CONFIG][CONF_IMAGE_CONFIG_TRIM_LEFT]
    trim_right = entry.options[CONF_IMAGE_CONFIG][CONF_IMAGE_CONFIG_TRIM_RIGHT]
    trim_top = entry.options[CONF_IMAGE_CONFIG][CONF_IMAGE_CONFIG_TRIM_TOP]
    trim_bottom = entry.options[CONF_IMAGE_CONFIG][CONF_IMAGE_CONFIG_TRIM_BOTTOM]
    image_config = ImageConfig(scale, rotate, TrimConfig(trim_left, trim_right, trim_top, trim_bottom))

    colors = ColorsPalette({SupportedColor(k): tuple(v) for k, v in entry.options[CONF_COLORS].items()},
                           {k: tuple(v) for k, v in entry.options[CONF_ROOM_COLORS].items()})

    drawables = [Drawable(e) for e in entry.options[CONF_DRAWABLES]]
    sizes = Sizes({Size(k): v for k, v in entry.options[CONF_SIZES].items()})
    texts = []

    config = XiaomiCloudMapExtractorConnectorConfiguration(
        host,
        token,
        username,
        password,
        server,
        used_api,
        device_id,
        mac,
        model,
        image_config,
        colors,
        drawables,
        sizes,
        texts,
    )
    return config
