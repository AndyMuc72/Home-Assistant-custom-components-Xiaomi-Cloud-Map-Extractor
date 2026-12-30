"""Exercise the manual pulse without a robot or Home Assistant."""
import ast
import asyncio
from pathlib import Path
from types import SimpleNamespace as NS
import unittest
from unittest.mock import AsyncMock, Mock


class Drive(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).parents[1] / "custom_components/xiaomi_cloud_map_extractor"
        env = dict(monotonic=Mock(side_effect=[1, 1, 1.2]), HomeAssistantError=RuntimeError)
        for path in (root / "vacuum.py", root / "jonr/device.py"):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            methods = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)
                       and n.name in ("_drive_step", "xtl_drive_ready", "xtl_manual_control")]
            exec(compile(ast.Module(methods, []), str(path), "exec"), env)
        dev = type("Device", (), {k:v for k,v in env.items() if k.startswith("xtl_")})()
        self.client = Mock()
        dev.xtl_drive_client = lambda: self.client
        dev.profile = NS(profile_id="xtl.xm2216")
        prop = lambda i: NS(siid=17, piid=i)
        dev._xtl_core = lambda: NS(status=prop(2), fault=prop(35), station_error=prop(79),
                                   robot_status=prop(80), battery=prop(81),
                                   manual_control=NS(siid=17, aiid=49))
        dev._in_params = lambda action, args: args
        self._device = dev
        self._drive_cancel = Mock()
        self._drive_cancel.is_set.return_value = False
        self.rows = [dict(siid=17, piid=i, code=0, value=int(i==2)) for i in (2,35,79)]
        self.drive = lambda: env["_drive_step"](self, 1, 4)
        self.worker = env["_drive_step"]
        self.clock = env["monotonic"]

    def dock(self, status=13, battery=20, station="ChargeAsleep"):
        self.rows[0]["value"] = status
        self.rows.extend(dict(siid=17, piid=i, code=0, value=v)
                         for i,v in [(80,station),(81,battery)])
        self.client.send.side_effect = [self.rows, {"code":0}, {"code":0}, self.rows]

    def test_direct_undock(self):
        self.dock()
        trace = []
        self.worker(self, 1, 4, None, trace.append, True)
        actions = [c.args[1] for c in self.client.send.call_args_list if c.args[0]=="action"]
        self.assertEqual([(a["aiid"],a["in"]) for a in actions], [(49,[1]),(49,[0])])
        self.assertIn("Nach Stopp: Status 13", trace[-1])

    def test_docked_forward(self):
        self.dock(9, 100, "Charged")
        self.drive()

    def blocked(self, command=1, undock=False):
        with self.assertRaises(RuntimeError):
            self.worker(self, command, 4, None, lambda msg: None, undock)
        self.assertEqual(self.client.send.call_count, 1)

    def test_low_battery(self):
        self.dock(battery=19)
        self.blocked()

    def test_reverse(self):
        self.dock()
        self.blocked(4)

    def test_busy_station(self):
        self.dock(station="Drying")
        self.blocked()

    def test_not_docked(self):
        self.dock(status=1)
        self.blocked(undock=True)

    def test_fault(self):
        self.dock()
        self.rows[1]["value"] = 1
        self.blocked()

    def test_map_refresh_is_not_a_drive_command(self):
        path = Path(__file__).parents[1] / "custom_components/xiaomi_cloud_map_extractor/vacuum.py"
        tree = ast.parse(path.read_text(encoding="utf-8"))
        method = next(n for n in ast.walk(tree) if isinstance(n, ast.AsyncFunctionDef)
                      and n.name == "async_remote_step")
        env = dict(monotonic=Mock(side_effect=[1, 1.5, 3, 5]))
        exec(compile(ast.Module([method], []), str(path), "exec"), env)
        coord = Mock(async_refresh=AsyncMock())
        self._host = "test"
        self._remote_refresh_at = 0
        self.hass = NS(data={"xcme_wall_maps": {"test": coord}})
        for enabled in (True, True, True, False):
            coord.is_auto_updating.return_value = enabled
            asyncio.run(env["async_remote_step"](self, "refresh"))
        self.assertEqual(coord.async_refresh.await_count, 2)
        self.client.send.assert_not_called()

    def test_spot_readiness(self):
        for status, station, battery, allowed in [(1,"None",20,True),(1,"Idle",10,False),
                                                   (13,"ChargeAsleep",90,False),(1,"Charging",90,False)]:
            self.rows = self.rows[:3]
            self.dock(status, battery, station)
            self.assertEqual(self._device.xtl_drive_ready(self.client,0,Mock(),spot=True),allowed)

    def test_spot_sequence(self):
        path = Path(__file__).parents[1] / "custom_components/xiaomi_cloud_map_extractor/vacuum.py"
        tree = ast.parse(path.read_text(encoding="utf-8"))
        method = next(n for n in ast.walk(tree) if getattr(n,"name","")=="_run_remote")
        sleep = AsyncMock()
        env = dict(asyncio=NS(sleep=sleep), HomeAssistantError=RuntimeError)
        exec(compile(ast.Module([method], []), str(path), "exec"), env)
        self._lock = asyncio.Lock()
        self.async_schedule_update_ha_state = Mock()
        self.hass = NS(async_add_executor_job=AsyncMock(side_effect=lambda fn,*args:fn(*args)))
        self._spot_ready = Mock(return_value=True)
        action = self._device.xtl_remote_action = Mock()
        def start():
            asyncio.run(env["_run_remote"](self,"spot",None,Mock()))
        start()
        self.assertEqual([c.args for c in action.call_args_list],[(),(True,)])
        sleep.assert_awaited_once_with(1)
        action.reset_mock()
        sleep.side_effect = lambda _: setattr(self._drive_cancel.is_set,"return_value",True)
        with self.assertRaises(RuntimeError):
            start()
        action.assert_called_once_with()
        self._drive_cancel.is_set.return_value = False
        action.reset_mock()
        action.side_effect = RuntimeError("exit")
        with self.assertRaisesRegex(RuntimeError,"exit"):
            start()
        action.assert_called_once_with()

    def test_pulse(self):
        self.client.send.side_effect = [self.rows, {"code":0}, {"code":0}, self.rows]
        self.drive()
        self.assertAlmostEqual(self._drive_cancel.wait.call_args.args[0], 0.6)
        self.assertEqual([c.args[1]["in"] for c in self.client.send.call_args_list[1:3]], [[1],[0]])

    def test_hold_deadlines(self):
        for until, expected in [(1.8, 0.6), (9, 2.8)]:
            self.clock.side_effect = [1, 1, 1.2, 1.2+expected, 1.2+expected]
            self.client.send.side_effect = [self.rows, {"code":0}, {"code":0}]
            self._drive_cancel.wait.return_value = True
            self.worker(self, 1, 4, {"until":until})
            self.assertAlmostEqual(self._drive_cancel.wait.call_args.args[0], expected)
            self.assertEqual(self.client.send.call_args_list[-2].args[1]["in"], [0])

    def test_expired_before_drive(self):
        self.client.send.side_effect = [self.rows, {"code":0}]
        with self.assertRaisesRegex(RuntimeError, "abgelaufen"):
            self.worker(self, 1, 4, {"until":0.9})
        self.assertEqual(self.client.send.call_count, 2)
        self.assertEqual(self.client.send.call_args.args[1]["in"], [0])

    def test_missing_status(self):
        self.client.send.return_value = self.rows[:-1]
        with self.assertRaises(RuntimeError):
            self.drive()
        self.assertEqual(self.client.send.call_count, 1)

    def test_timeout(self):
        self.client.send.side_effect = [self.rows, TimeoutError(), {"code":0}]
        with self.assertRaises(TimeoutError):
            self.drive()
        self.assertEqual(self.client.send.call_args.args[1]["in"], [0])
        self._drive_cancel.wait.assert_not_called()


if __name__ == "__main__":
    unittest.main()
