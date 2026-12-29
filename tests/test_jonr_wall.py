"""Verify the single-wall trial without a Home Assistant or device connection."""
import ast
import asyncio
import json
import re
import runpy
import unittest
from pathlib import Path
from time import monotonic
from types import SimpleNamespace as Obj
from unittest.mock import AsyncMock, Mock

root = Path(__file__).resolve().parents[1] / "custom_components/xiaomi_cloud_map_extractor"
wall = runpy.run_path(str(root / "jonr/wall.py"))
module = ast.parse((root / "vacuum.py").read_text(encoding="utf8"))
method = next(n for n in ast.walk(module) if getattr(n, "name", "") == "async_add_virtual_wall")
exec(compile(ast.Module([method], []), "vacuum.py", "exec"),
     dict(wall, HomeAssistantError=RuntimeError, asyncio=Obj(sleep=AsyncMock()),
          re=re, monotonic=monotonic), globals())


class WallTest(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.frame = [337,188,242,276,0]
        self.fields = {"4":{"status":"ok","raw":"0,1,397,264,519,264"},"5":{"status":"empty"}}
        self.points = [410,310,440,310]
        old = dict(kind="wall",field=4,id=0,type=1,points=[[397,264],[519,264]])
        self.report = dict(fields=self.fields,areas=[old])
        self.data = Obj(_jonr_zone_frame=self.frame, _jonr_limit_report=self.report,
                        additional_parameters=dict(jonr_map_id="1",jonr_bounds=[337,188,578,463],
                                                   xtl_raw_charger_position=dict(x=400,y=380)))
        result = Obj(last_successful_update_timestamp=0,status=Obj(name="OK"),map_data=self.data)
        async def refresh():
            result.last_successful_update_timestamp += 1
            if self.echo and result.last_successful_update_timestamp == 2:
                new = dict(old,id=1,points=[[440,310],[410,310]])
                self.data._jonr_limit_report = dict(fields=self.fields,areas=[old,new])
        self.echo = True
        coord = Obj(data=result,force_update_data=refresh,last_update_success=True)
        async def job(fn,*args):
            return fn(*args)
        self.dev = Mock()
        self.dev.wall_device_info.return_value = ("xtl.vacuum.xm2216","4.5.6_0805")
        self.dev.status.return_value = Obj(raw_status=13,station_status_raw="ChargeAsleep",fault=0,station_error_raw=0)
        self.dev.xtl_add_wall_once.return_value = {"code":0}
        self.entity = Obj(_device=self.dev,_host="test",_lock=asyncio.Lock(),wall_busy=False,
                          _last_request=0,wall_store=Obj(async_load=AsyncMock(return_value=None),async_save=AsyncMock()),
                          hass=Obj(data={"xcme_wall_maps":{"test":coord}},async_add_executor_job=job))

    def send(self):
        return async_add_virtual_wall(self.entity,"1",self.frame,self.fields,self.points,"ADD_ONE_WALL")

    async def test_success(self):
        await self.send()
        self.dev.xtl_add_wall_once.assert_called_once()
        packet = json.loads(self.dev.xtl_add_wall_once.call_args.args[0])
        self.assertEqual(packet,dict(index=0,total=1,virtuaList=[
            dict(type=1,mapId=1,action="add",mode=1,aid=1,isActive=True,point="410,310,440,310")]))
        self.assertEqual(self.entity.wall_store.async_save.await_count,2)

    async def test_unconfirmed(self):
        self.echo = False
        self.dev.xtl_add_wall_once.side_effect = TimeoutError
        with self.assertRaises(RuntimeError):
            await self.send()
        self.entity._last_request = 0
        self.entity.wall_store.async_load.return_value = self.entity.wall_store.async_save.call_args.args[0]
        with self.assertRaises(RuntimeError):
            await self.send()
        self.dev.xtl_add_wall_once.assert_called_once()

    async def test_blocked(self):
        for self.points in ([400,380,420,380],[410,310,411,310],[397,264,519,264],[330,310,370,310]):
            with self.assertRaises(RuntimeError):
                await self.send()
        self.points = [410,310,440,310]
        self.fields = {}
        with self.assertRaises(RuntimeError):
            await self.send()
        self.fields = self.report["fields"]
        self.dev.status.return_value.raw_status = 18
        with self.assertRaises(RuntimeError):
            await self.send()
        self.dev.xtl_add_wall_once.assert_not_called()


if __name__ == "__main__":
    unittest.main()
