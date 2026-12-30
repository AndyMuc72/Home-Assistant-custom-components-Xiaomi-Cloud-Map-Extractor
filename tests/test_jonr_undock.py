"""Transport-free checks of the undock worker."""
import ast
import asyncio
from threading import Event
from time import monotonic
from pathlib import Path
from types import SimpleNamespace as NS
import unittest
from unittest.mock import Mock


class Position(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        src = Path(__file__).parents[1] / "custom_components/xiaomi_cloud_map_extractor/vacuum.py"
        tree = ast.parse(src.read_text(encoding="utf-8"))
        methods = [n for n in ast.walk(tree) if getattr(n, "name", "") in
                   ("_undock_position", "_undock_with_position")]
        env = dict(asyncio=asyncio, Event=Event, monotonic=monotonic, HomeAssistantError=RuntimeError)
        exec(compile(ast.Module(methods, []), str(src), "exec"), env)
        self._undock_position = env["_undock_position"].__func__
        self.trace = []
        self.run_worker = lambda: env["_undock_with_position"](self, self.trace.append)
        self._drive_cancel = Event()
        self._host = "test"
        self._device = Mock()
        self.pos = dict(vacuum_position_source="map", vacuum_position=dict(x=10,y=20))
        data = NS(_jonr_positions=self.pos, additional_parameters={"jonr_map_id":"1"})
        self.coord = Mock(data=NS(map_data=data,status=NS(name="OK")), last_update_success=True)
        async def sample():
            self.coord._map_received = monotonic()
        self.coord.async_refresh = sample
        self.hass = NS(data={"xcme_wall_maps":{"test":self.coord}}, async_create_task=asyncio.create_task,
                       async_add_executor_job=self.drive)

    async def drive(self, worker, cancel, deadline, changed, log):
        check = self.coord.async_add_listener.call_args.args[0]
        check()
        self.assertFalse(changed.is_set())
        self.change()
        check()
        self.assertTrue(changed.is_set())

    async def test_position(self):
        self.change = lambda: self.pos["vacuum_position"].update(y=21)
        await self.run_worker()
        self.coord.async_add_listener.return_value.assert_called_once()

    async def test_failed_map(self):
        self.change = lambda: setattr(self.coord.data.status, "name", "FAILED_MAP_DOWNLOAD")
        await self.run_worker()
        self.assertIn("FAILED_MAP_DOWNLOAD", self.trace[-1])

    async def test_gap_then_movement(self):
        async def drive(worker, cancel, deadline, changed, log):
            check = self.coord.async_add_listener.call_args.args[0]
            self.pos.update(vacuum_position_source="unavailable")
            check()
            self.assertFalse(changed.is_set())
            self.pos.update(vacuum_position_source="map", vacuum_position=dict(x=11,y=20))
            check()
            self.assertTrue(changed.is_set())
        self.hass.async_add_executor_job = drive
        await self.run_worker()
        self.assertIn("Δx 1, Δy 0", self.trace[-1])

    async def test_gap_timeout_and_recovery(self):
        for recover in (True, False):
            async def drive(worker, cancel, deadline, changed, log):
                check = self.coord.async_add_listener.call_args.args[0]
                self.pos.update(vacuum_position_source="unavailable")
                check()
                self.assertFalse(changed.is_set())
                await asyncio.sleep(.4)
                if recover:
                    self.pos.update(vacuum_position_source="map")
                check()
                await asyncio.sleep(1.2)
                self.assertEqual(changed.is_set(), not recover)
            self.hass.async_add_executor_job = drive
            await self.run_worker()

    async def test_map_switch(self):
        self.change = lambda: self.coord.data.map_data.additional_parameters.update(jonr_map_id="2")
        await self.run_worker()
        self.assertIn("Karte gewechselt", self.trace[-1])

    async def test_cached_origin(self):
        self.pos["vacuum_position_source"] = "last_known"
        with self.assertRaisesRegex(RuntimeError, "Startposition"):
            await self.run_worker()
        self.coord.async_add_listener.assert_not_called()


class Undock(unittest.TestCase):
    def setUp(self):
        src = Path(__file__).parents[1] / "custom_components/xiaomi_cloud_map_extractor/jonr/device.py"
        tree = ast.parse(src.read_text(encoding="utf-8"))
        method = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "xtl_undock")
        self.client = Mock()
        self.cancel = Mock()
        self.cancel.is_set.return_value = self.cancel.wait.return_value = False
        self.now = 1
        def wait(seconds):
            self.now += seconds
            return self.cancel.wait.return_value
        self.cancel.wait.side_effect = wait
        env = dict(MiotDevice=Mock(return_value=self.client), time=NS(monotonic=lambda: self.now))
        exec(compile(ast.Module([method], []), str(src), "exec"), env)
        p = lambda i: NS(siid=17, piid=i, aiid=i)
        core = NS(status=p(2), robot_status=p(49), fault=p(35), station_error=p(79),
                  battery=p(1), start=p(1), stop=p(3), start_in=(1, "[]"))
        dev = NS(profile=NS(profile_id="xtl.xm2216"), host="", token="",
                 _xtl_core=lambda: core, _in_params=lambda cmd, args: args)
        self.changed = Mock()
        self.changed.is_set.return_value = False
        self.changed.wait.side_effect = wait
        self.trace = []
        self.run_worker = lambda: env["xtl_undock"](dev, self.cancel, 7, self.changed, self.trace.append)
        self.docked = self.rows(13, "Charged", 0, 0, 90)
        self.ok = {"code": 0}

    def rows(self, *values):
        return [dict(siid=17, piid=i, value=v, code=0)
                for i, v in zip([2,49,35,79,1] if len(values)==5 else [2,35,49], values)]

    def commands(self):
        return [call.args[1]["aiid"] for call in self.client.send.call_args_list if call.args[0]=="action"]

    def test_normal(self):
        self.changed.wait.side_effect = [False]*9 + [True]
        self.client.send.side_effect = [self.docked, self.ok] + [self.rows(7,0,"ChargeAsleep")]*9 + [self.ok, self.rows(1,0,"Idle")]
        self.run_worker()
        self.assertIn("Status 7 · Station ChargeAsleep · Fehler 0", self.trace)
        self.assertIn("Nach Stopp: Status 1 · Station Idle · Fehler 0", self.trace)
        self.assertEqual(self.changed.wait.call_count, 10)
        self.assertIn("Stopp angefordert: Kartensignal", self.trace)
        self.assertEqual(self.commands(), [1,3])

    def test_motion_before_cleaning_status(self):
        self.changed.wait.side_effect = [True]
        self.client.send.side_effect = [self.docked, self.ok, self.ok, self.rows(1,0)]
        self.run_worker()
        self.assertEqual(self.commands(), [1,3])

    def test_still_docked(self):
        self.client.send.side_effect = [self.docked, self.ok] + [self.rows(13,0)]*17 + [self.ok] + [self.rows(13,0)]*10
        with self.assertRaisesRegex(RuntimeError, "Angedockt"):
            self.run_worker()
        self.assertEqual(self.commands(), [1,3])

    def test_fault_interrupts_start(self):
        self.client.send.side_effect = [self.docked, self.ok, self.rows(7,0), self.rows(8,1), self.ok, self.rows(8,1)]
        with self.assertRaisesRegex(RuntimeError, "Fehlerstatus"):
            self.run_worker()
        self.assertEqual(self.commands(), [1,3])

    def test_busy_or_low(self):
        for data in [(18,"HotDry",0,0,90), (13,"Charged",0,0,10)]:
            self.client.send.return_value = self.rows(*data)
            with self.assertRaises(RuntimeError):
                self.run_worker()
        self.assertEqual(self.commands(), [])

    def test_lost_start(self):
        self.client.send.side_effect = [self.docked, TimeoutError(), self.ok]
        with self.assertRaises(TimeoutError):
            self.run_worker()
        self.assertEqual(self.commands(), [1,3])

    def test_cancel(self):
        self.cancel.is_set.side_effect = lambda: bool(self.commands())
        self.client.send.side_effect = [self.docked, self.ok, self.ok]
        self.run_worker()
        self.assertIn("Stopp angefordert: Abbruch", self.trace)
        self.assertEqual(self.commands(), [1,3])

    def test_stop_failure(self):
        self.changed.wait.side_effect = [False]*6 + [True]
        self.client.send.side_effect = [self.docked, self.ok] + [self.rows(7,0)]*6 + [TimeoutError()]*3
        with self.assertRaisesRegex(RuntimeError, "Stopp"):
            self.run_worker()
        self.assertEqual(self.commands(), [1,3,3,3])


if __name__ == "__main__":
    unittest.main()
