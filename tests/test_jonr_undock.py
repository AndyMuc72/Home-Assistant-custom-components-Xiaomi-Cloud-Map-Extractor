"""Transport-free checks of the undock worker."""
import ast
from pathlib import Path
from types import SimpleNamespace as NS
import unittest
from unittest.mock import Mock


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
        self.run_worker = lambda: env["xtl_undock"](dev, self.cancel, 7)
        self.docked = self.rows(13, "Charged", 0, 0, 90)
        self.ok = {"code": 0}

    def rows(self, *values):
        return [dict(siid=17, piid=i, value=v, code=0)
                for i, v in zip([2,49,35,79,1] if len(values)==5 else [2,35], values)]

    def commands(self):
        return [call.args[1]["aiid"] for call in self.client.send.call_args_list if call.args[0]=="action"]

    def test_normal(self):
        self.client.send.side_effect = [self.docked, self.ok] + [self.rows(7,0)]*6 + [self.ok, self.rows(1,0)]
        self.run_worker()
        self.assertAlmostEqual(self.now, 3.6)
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
        self.cancel.wait.return_value = True
        self.client.send.side_effect = [self.docked, self.ok, self.ok]
        self.run_worker()
        self.assertEqual(self.commands(), [1,3])

    def test_stop_failure(self):
        self.client.send.side_effect = [self.docked, self.ok] + [self.rows(7,0)]*6 + [TimeoutError()]*3
        with self.assertRaisesRegex(RuntimeError, "Stopp"):
            self.run_worker()
        self.assertEqual(self.commands(), [1,3,3,3])


if __name__ == "__main__":
    unittest.main()
