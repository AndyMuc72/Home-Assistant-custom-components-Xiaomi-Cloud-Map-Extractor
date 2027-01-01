import ast
import runpy
from types import SimpleNamespace
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

prepare = runpy.run_path(str(Path(__file__).parents[1] /
    "custom_components/xiaomi_cloud_map_extractor/jonr/stop.py"))["prepare_job"]


@patch("time.sleep")
class Replacement(unittest.TestCase):
    def setUp(self):
        self.device = Mock()
        core = self.device.core
        self.idle = {core.status: 1, core.robot_status: "None", core.station_error: 0, core.fault: 0}
        self.busy = {**self.idle, core.status: 7, core.robot_status: "HotDry"}

    def test_wait_for_both(self, sleep):
        self.device._batch_get.side_effect = [self.busy, self.busy, self.busy, self.idle]
        prepare(self.device)
        self.device.stop.assert_called_once()
        self.device.xtl_stop_dry_mop.assert_called_once()
        self.assertEqual(sleep.call_count, 2)

    def test_timeout(self, sleep):
        self.device._batch_get.return_value = self.busy
        with self.assertRaisesRegex(ValueError, "Stopp nicht bestätigt"):
            prepare(self.device)

    def test_idle(self, sleep):
        self.device._batch_get.return_value = self.idle
        prepare(self.device)
        self.device.stop.assert_not_called()

    def test_unknown(self, sleep):
        self.device._batch_get.return_value = {}
        with self.assertRaises(ValueError):
            prepare(self.device)
        self.device.stop.assert_not_called()


class Resume(unittest.IsolatedAsyncioTestCase):
    async def test_start_or_resume(self):
        path = Path(__file__).parents[1] / "custom_components/xiaomi_cloud_map_extractor/vacuum.py"
        tree = ast.parse(path.read_text(encoding="utf-8"))
        start = next(n for n in ast.walk(tree) if getattr(n, "name", "") == "async_start")
        prepare_job = Mock()
        env = dict(prepare_job=prepare_job, VacuumActivity=SimpleNamespace(PAUSED="paused"))
        exec(compile(ast.Module([start], []), str(path), "exec"), env)
        self._stop_generation = 0
        self._device = Mock()
        self._attr_activity = "paused"
        self._device._batch_get.return_value = {self._device.core.status: 6}
        await env["async_start"](self)
        prepare_job.assert_not_called()
        self._device.start.assert_called_once_with(activity="paused")
        self._device._batch_get.return_value = {self._device.core.status: 1}
        with self.assertRaises(ValueError):
            await env["async_start"](self)
        self._attr_activity = "idle"
        await env["async_start"](self)
        prepare_job.assert_called_once_with(self._device)
        self._device.start.assert_called_with()

    async def _command(self, action):
        action()
