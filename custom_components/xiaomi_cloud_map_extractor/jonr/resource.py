"""Install the bundled card once, without editing user YAML."""
import logging

VERSION = "1.5.3-beta.15"
URL = f"/xcme-jonr.js?v={VERSION}"
LOGGER = logging.getLogger(__name__)


async def register(resources):
    await resources.async_get_info()
    existing = [r for r in (resources.async_items() or [])
                if r.get("url", "").partition("?")[0] == "/xcme-jonr.js"]
    if not existing:
        await resources.async_create_item({"res_type": "module", "url": URL})
    elif existing[0]["url"] != URL or existing[0].get("type") != "module":
        await resources.async_update_item(existing[0]["id"], {"url": URL, "res_type": "module"})


def schedule_resource(hass):
    from homeassistant.helpers.start import async_at_started

    async def install(_hass):
        try:
            from homeassistant.components.lovelace.const import LOVELACE_DATA, MODE_STORAGE
            dashboard = hass.data[LOVELACE_DATA]
            if dashboard.resource_mode == MODE_STORAGE:
                await register(dashboard.resources)
            else:
                LOGGER.info("YAML resources: add %s as module", URL)
        except Exception:
            LOGGER.exception("Cannot register JONR card; add %s as module manually", URL)

    async_at_started(hass, install)
