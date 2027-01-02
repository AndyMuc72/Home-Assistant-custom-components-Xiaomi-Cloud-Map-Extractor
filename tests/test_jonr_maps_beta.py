import ast
import asyncio
import json
import unittest
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import AsyncMock, Mock
from time import monotonic

ROOT = Path(__file__).resolve().parents[1] / "custom_components/xiaomi_cloud_map_extractor"


def extract(file, name):
    node = next(n for n in ast.walk(ast.parse((ROOT / file).read_text(encoding="utf8")))
                if getattr(n, "name", None) == name)
    scope = dict(json=json, monotonic=monotonic, HomeAssistantError=ValueError,
                 asyncio=NS(sleep=AsyncMock()))
    exec(compile(ast.Module([node], type_ignores=[]), file, "exec"), scope)
    return scope[name]


class Maps(unittest.IsolatedAsyncioTestCase):
    def test_saved(self):
        parse = extract("jonr/spec/profiles/xtl.py", "xtl_parse_map_infos_catalog")
        rows = [dict(mapId=i, saved=1, status=1) for i in [0, -1, 2, "03"]]
        rows.extend([dict(mapId=4), dict(mapId=5, saved=0)])
        self.assertEqual([r["id"] for r in parse(rows, strict=True)], [2])

    async def test_switch(self):
        switch = extract("vacuum.py", "_switch_saved_map")
        result = NS(last_successful_update_timestamp=1, status=NS(name="OK"),
                    map_data=NS(additional_parameters={"jonr_map_id": "2"}))
        coord = NS(data=result, last_update_success=True, force_update_data=AsyncMock())
        status = NS(raw_status=9, station_status_raw="Charging", fault=0, station_error_raw=0, battery=80)
        device = NS(profile=NS(profile_id="xtl.xm2216"), status=lambda: status, set_current_map=Mock())
        robot = NS(_device=device, _saved_maps=[dict(id=2, cur=1)], _host="test",
                   _last_request=-100, _stop_generation=0, _cycle_active=False, _room_job=None,
                   _zone_job=None, wall_busy=False, _read_floors=AsyncMock(),
                   hass=NS(data={"xcme_wall_maps":{"test":coord}},
                           async_add_executor_job=AsyncMock(side_effect=lambda fn,*args:fn(*args))))
        for target, confirm in [("0","SWITCH:0"), ("2","")]:
            with self.assertRaises(ValueError):
                await switch(robot, target, confirm)
        device.set_current_map.assert_not_called()
        with self.assertRaisesRegex(ValueError, "unbestätigt"):
            await switch(robot, "2", "SWITCH:2")
        robot._last_request = -100
        coord.force_update_data.side_effect = lambda:setattr(result, "last_successful_update_timestamp", 2)
        await switch(robot, "2", "SWITCH:2")
        device.set_current_map.assert_called_with(2)
