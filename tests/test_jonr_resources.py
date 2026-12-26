import asyncio
from pathlib import Path
from runpy import run_path
from unittest.mock import AsyncMock, Mock

module = run_path(str(Path(__file__).parents[1] /
                      "custom_components/xiaomi_cloud_map_extractor/jonr/resource.py"))


def test_resource_registration():
    resources = AsyncMock()
    resources.async_items = Mock(return_value=[{"url": "/other.js"}])
    asyncio.run(module["register"](resources))
    resources.async_create_item.assert_awaited_once_with({"url": module["URL"], "res_type": "module"})
    resources.async_items.return_value = [{"url": "/xcme-jonr.js?v=7", "type":"module", "id":"a"}]
    asyncio.run(module["register"](resources))
    resources.async_update_item.assert_awaited_once_with("a", {"url": module["URL"], "res_type":"module"})
    resources.async_items.return_value[0]["url"] = module["URL"]
    asyncio.run(module["register"](resources))
    assert resources.async_update_item.await_count == resources.async_create_item.await_count == 1
