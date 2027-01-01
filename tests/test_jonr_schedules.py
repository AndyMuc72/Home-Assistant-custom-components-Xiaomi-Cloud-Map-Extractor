import runpy
import ast
import asyncio
from functools import partial
from unittest.mock import Mock, AsyncMock
import unittest
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

s = runpy.run_path(str(Path(__file__).parents[1] / "custom_components/xiaomi_cloud_map_extractor/jonr/schedules.py"))


class Schedules(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 10, 25, 2, 30)
        self.plan = dict(enabled=True, time="02:30", days=[6])
        self.status = SimpleNamespace(raw_status=13, station_status_raw="ChargeAsleep", battery=90,
                                      station_error_raw=0, fault=0)

    def test_once_per_day(self):
        self.assertTrue(s["due"](self.plan, self.now))
        self.plan["last"] = "2026-10-25 02:30"
        self.assertFalse(s["due"](self.plan, self.now.replace(fold=1)))
        self.assertEqual(s["next_run"](self.plan, self.now), "2026-11-01 02:30")

    def test_no_catchup(self):
        self.assertFalse(s["due"](self.plan, self.now.replace(minute=31)))
        self.assertFalse(s["due"](self.plan, self.now.replace(day=26)))
        self.plan["enabled"] = False
        self.assertFalse(s["due"](self.plan, self.now))
        self.assertIsNone(s["next_run"](self.plan, self.now))

    def test_quiet(self):
        self.assertTrue(s["blocked"](self.status, "on", "22:00 - 07:00", self.now))
        self.assertIsNone(s["blocked"](self.status, "on", "22:00 - 07:00", self.now.replace(hour=7)))
        self.assertIsNone(s["blocked"](self.status, "off", None, self.now))

    def test_guards(self):
        for key, value in (("battery", 19), ("fault", 1), ("raw_status", 5), ("station_status_raw", "WashMop")):
            state = SimpleNamespace(**{**vars(self.status), key: value})
            self.assertTrue(s["blocked"](state, "off", None, self.now))


class Execution(unittest.IsolatedAsyncioTestCase):
    async def test_dispatch(self):
        source = Path(__file__).parents[1] / "custom_components/xiaomi_cloud_map_extractor/vacuum.py"
        methods = {"_schedule_tick", "_start_selection", "_store_schedules", "_schedule_attrs", "async_run_schedule"}
        nodes = [n for n in ast.walk(ast.parse(source.read_text(encoding="utf8")))
                 if isinstance(n, (ast.AsyncFunctionDef, ast.FunctionDef)) and n.name in methods]
        ns = dict(s, partial=partial, HomeAssistantError=ValueError, monotonic=lambda: 500,
                  dt_util=SimpleNamespace(now=lambda: datetime(2026, 10, 25, 2, 30)),
                  read_settings=lambda *_: {"disturb": "off"}, xtl_dnd_label=str, xtl_parse_dnd=str)
        exec(compile(ast.Module(nodes, []), str(source), "exec"), ns)
        robot = type("Robot", (), {k: ns[k] for k in methods})()
        robot._lock, robot._remote_stop_lock = asyncio.Lock(), asyncio.Lock()
        robot._stop_generation = robot._last_request = 0
        robot._cycle_active = robot.wall_busy = False
        robot._attr_fan_speed = robot._room_job = None
        robot._attr_extra_state_attributes = {"active_floor": "1"}
        robot._map = lambda: (0, None, {"7": "", "3": ""}, None, "1")
        robot.schedule_store = AsyncMock()
        robot.preference_store = AsyncMock()
        robot.preferences = {}
        robot.async_write_ha_state = robot.async_schedule_update_ha_state = Mock()
        robot.hass = SimpleNamespace(async_add_executor_job=AsyncMock(side_effect=lambda f,*a: f(*a)))
        robot._device = Mock()
        status = robot._device.status.return_value
        status.battery, status.station_status_raw = 80, "Charged"
        status.fault = status.station_error_raw = 0
        plan = dict(enabled=True, time="02:30", days=[6], room_ids=[7, 3], map_id="1", mode="both", passes=2)
        for raw in [7, 13]:
            status.raw_status = raw
            robot.schedules = {"test": plan}
            await robot._schedule_tick(None)
            await robot._schedule_tick(None)
            if raw == 7:
                robot._device.start_rooms.assert_not_called()
        robot._device.stop.assert_not_called()
        robot._device.start_rooms.assert_called_once_with([7, 3], "both", 2, zone=None)
        robot._device.start_rooms.reset_mock()
        robot._room_job = None
        robot._last_request = 0
        disabled = dict(plan, enabled=False, time="17:00")
        robot.schedules = {"test": disabled.copy()}
        status.raw_status = 7
        with self.assertRaises(ValueError):
            await robot.async_run_schedule("test")
        robot._device.start_rooms.assert_not_called()
        status.raw_status = 13
        await robot.async_run_schedule("test")
        robot._device.start_rooms.assert_called_once_with([7, 3], "both", 2, zone=None)
        self.assertEqual(robot.schedules["test"], disabled)
