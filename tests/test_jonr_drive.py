"""Exercise the manual pulse without a robot or Home Assistant."""
import ast
from pathlib import Path
from types import SimpleNamespace as NS
import unittest
from unittest.mock import Mock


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
        prop = lambda i: NS(siid=17, piid=i)
        dev._xtl_core = lambda: NS(status=prop(2), fault=prop(35), station_error=prop(79),
                                   manual_control=NS(siid=17, aiid=49))
        dev._in_params = lambda action, args: args
        self._device = dev
        self._drive_cancel = Mock()
        self._drive_cancel.is_set.return_value = False
        self.rows = [dict(siid=17, piid=i, code=0, value=int(i==2)) for i in (2,35,79)]
        self.drive = lambda: env["_drive_step"](self, 1, 4)
        self.worker = env["_drive_step"]
        self.clock = env["monotonic"]

    def test_pulse(self):
        self.client.send.side_effect = [self.rows, {"code":0}, {"code":0}]
        self.drive()
        self.assertAlmostEqual(self._drive_cancel.wait.call_args.args[0], 0.6)
        self.assertEqual([c.args[1]["in"] for c in self.client.send.call_args_list[1:]], [[1],[0]])

    def test_hold_deadlines(self):
        for until, expected in [(1.8, 0.6), (9, 2.8)]:
            self.clock.side_effect = [1, 1, 1.2, 1.2+expected, 1.2+expected]
            self.client.send.side_effect = [self.rows, {"code":0}, {"code":0}]
            self._drive_cancel.wait.return_value = True
            self.worker(self, 1, 4, {"until":until})
            self.assertAlmostEqual(self._drive_cancel.wait.call_args.args[0], expected)
            self.assertEqual(self.client.send.call_args.args[1]["in"], [0])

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
