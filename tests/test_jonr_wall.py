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
methods = [n for n in ast.walk(module) if getattr(n, "name", "") in
           ("_write_wall", "_store_draft", "async_save_limit_draft")]
exec(compile(ast.Module(methods, []), "vacuum.py", "exec"),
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
            if self.echo and result.last_successful_update_timestamp == 6:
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
        self.entity = Obj(_device=self.dev,_host="test",_lock=asyncio.Lock(),_draft_lock=asyncio.Lock(),wall_busy=False,
                          _last_request=0,wall_store=Obj(async_load=AsyncMock(return_value=None),async_save=AsyncMock()),
                          hass=Obj(data={"xcme_wall_maps":{"test":coord}},async_add_executor_job=job))

    async def test_shared_draft(self):
        e = self.entity
        e.drafts = {}
        e.draft_store = Obj(async_save=AsyncMock())
        e.async_write_ha_state = Mock()
        e._attr_extra_state_attributes = {"jonr_map_id":"1"}
        e._store_draft = _store_draft.__get__(e)
        zones = [dict(kind="wall",points=[[410,310],[440,310]])]
        async def save(revision, discard=False):
            await async_save_limit_draft(e,"1",revision,self.frame,self.fields,zones,discard)
        await save(0)
        self.assertEqual(e._attr_extra_state_attributes["limit_draft"]["zones"], zones)
        self.assertEqual(e.draft_store.async_save.call_args.args[0], e.drafts)
        with self.assertRaises(RuntimeError):
            await save(0,True)
        e.draft_store.async_save.side_effect = OSError()
        with self.assertRaises(OSError):
            await save(1,True)
        self.assertEqual(e.drafts["1"]["revision"],1)
        e.draft_store.async_save.side_effect = None
        await save(1,True)
        self.assertNotIn("zones",e.drafts["1"])
        with self.assertRaises(RuntimeError):
            await save(0)
        await save(2)
        with self.assertRaises(RuntimeError):
            await _write_wall(e,"1",self.frame,self.fields,self.points,"add",None,1)
        self.dev.xtl_add_wall_once.assert_not_called()
        await _write_wall(e,"1",self.frame,self.fields,self.points,"add",None,3)
        self.assertEqual(e.drafts["1"],dict(map_id="1",revision=4))

    def send(self):
        return _write_wall(self.entity,"1",self.frame,self.fields,self.points,"add",None)

    def test_zone_operations(self):
        for kind, field, mode in (("no_go",4,1), ("no_mop",5,2)):
            rid = 10 if field==4 else 0
            old = dict(kind=kind,field=field,id=rid,type=2,points=[[450,210],[470,210],[470,230],[450,230]])
            before = dict(fields=self.fields,areas=[self.report["areas"][0],old])
            self.data._jonr_limit_report = before
            for action in ("add","mod","del"):
                points = [480,210,500,210,500,230,480,230] if action!="del" else sum(old["points"],[])
                ident = None if action=="add" else rid
                packet = json.loads(wall["wall_request"](self.data,"1",self.frame,self.fields,points,action,ident,kind))
                item, = packet["virtuaList"]
                self.assertEqual((item["type"],item["mode"],item["action"]),(2,mode,action))
                self.assertEqual(item["point"],",".join(map(str,points)))
                self.assertEqual(item.get("id"),ident)
                expected = list(before["areas"] if action=="add" else before["areas"][:1])
                if action!="del":
                    expected.append(dict(old,id=rid+1,points=[[500,230],[500,210],[480,210],[480,230]]))
                after = dict(fields=self.fields,areas=expected)
                self.assertTrue(wall["confirmed"](before,after,points,action,ident,kind))
                self.assertFalse(wall["confirmed"](before,before,points,action,ident,kind))
                expected.pop(0)
                self.assertFalse(wall["confirmed"](before,after,points,action,ident,kind))
            for bad in ([380,360,420,360,420,400,380,400],[440,310,460,310,459,330,440,330]):
                with self.assertRaises(ValueError):
                    wall["wall_request"](self.data,"1",self.frame,self.fields,bad,"add",None,kind)

    def test_move_delete(self):
        area = self.report["areas"][0]
        for action in ("mod","del"):
            points = self.points if action=="mod" else [397,264,519,264]
            packet = json.loads(wall["wall_request"](self.data,"1",self.frame,self.fields,points,action,0))
            item, = packet["virtuaList"]
            self.assertEqual((item["id"],item["action"]),(0,action))
            self.assertNotIn("aid",item)
            after = dict(fields=self.fields,areas=[] if action=="del" else [
                dict(area,points=[points[2:],points[:2]])])
            self.assertTrue(wall["confirmed"](self.report,after,points,action,0))
            self.assertFalse(wall["confirmed"](self.report,self.report,points,action,0))
        with self.assertRaises(ValueError):
            wall["wall_request"](self.data,"1",self.frame,self.fields,self.points,"del",0)

    def test_wall_before_two_zones(self):
        from PIL import Image
        draw = runpy.run_path(str(root / "jonr/labels.py"))["draw_limits"]
        im = Image.new("RGB",(484,552))
        self.data._jonr_limits = [
            ("wall",[(520,321),(550,321)]),
            ("vacuum",[(334,373),(388,373),(388,391),(334,391)]),
            ("vacuum",[(472,266),(492,266),(492,278),(472,278)])]
        draw(im,self.data)
        self.assertTrue(im.getpixel((40,380))[0])
        self.assertTrue(im.getpixel((280,165))[0])
        self.assertIsNone(im.crop((110,370,484,411)).getbbox())

    async def test_success(self):
        await self.send()
        self.dev.xtl_add_wall_once.assert_called_once()
        packet = json.loads(self.dev.xtl_add_wall_once.call_args.args[0])
        self.assertEqual(packet,dict(index=0,total=1,virtuaList=[
            dict(type=1,mapId=1,action="add",mode=1,aid=1,isActive=True,point="410,310,440,310")]))
        self.assertEqual(self.entity.wall_store.async_save.await_count,2)

    async def test_live_update_during_send(self):
        coord = self.entity.hass.data["xcme_wall_maps"]["test"]
        def send(payload):
            coord.data.last_successful_update_timestamp += 1
            new = dict(kind="wall",field=4,id=1,type=1,points=[[410,310],[440,310]])
            self.data._jonr_limit_report = dict(fields=self.fields,areas=self.report["areas"]+[new])
            return {"code":0}
        self.dev.xtl_add_wall_once.side_effect = send
        sleep = _write_wall.__globals__["asyncio"].sleep
        sleep.reset_mock()
        await self.send()
        sleep.assert_not_awaited()
        self.dev.xtl_add_wall_once.assert_called_once()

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
