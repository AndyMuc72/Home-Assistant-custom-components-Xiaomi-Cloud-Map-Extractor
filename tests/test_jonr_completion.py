"""Verify completion transitions independently of Home Assistant."""
import ast
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock


class Completion(unittest.TestCase):
    def setUp(self):
        source = Path(__file__).parents[1] / "custom_components/xiaomi_cloud_map_extractor/vacuum.py"
        tree = ast.parse(source.read_text(encoding="utf-8"))
        method = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "_track_completion")
        self.notifications = Mock()
        self.preferences = {"enabled": True}
        self.clock = Mock()
        self._attr_extra_state_attributes = {"jonr_settings":{"disturb":"off"}, "quiet_hours":"22:00 - 07:00"}
        env = {"persistent_notification": self.notifications, "dt_util": self.clock}
        exec(compile(ast.Module([method], []), str(source), "exec"), env)
        self.track = env["_track_completion"]
        self._cycle_active = self._cycle_wet = False
        self._cycle_count = None
        self.hass = self.entity_id = self._attr_name = "test"

    def step(self, raw, count=10, mode=1):
        self.track(self, SimpleNamespace(raw_status=raw, total_clean_count=count, mode_raw=mode))

    def test_wet(self):
        for raw in [7, 6, 4, 12, 18, 11, 10, 9]:
            self.step(raw)
        notify = self.notifications.async_create
        notify.assert_not_called()
        self.step(13, 11)
        self.step(13, 11)
        notify.assert_called_once()
        self.assertIn("Schmutzwassertank", notify.call_args.args[1])

    def test_dry(self):
        self.step(7)
        self.step(9, 11)
        self.assertNotIn("Schmutzwasser", self.notifications.async_create.call_args.args[1])

    def test_quiet(self):
        self._attr_extra_state_attributes["jonr_settings"]["disturb"] = "on"
        self.clock.now.return_value.strftime.side_effect = ["22:00", "06:59", "07:00"]
        self.step(5)
        self.step(9, 11)
        self.step(9, 11)
        self.notifications.async_create.assert_not_called()
        self.step(9, 11)
        self.step(9, 11)
        self.notifications.async_create.assert_called_once()

    def test_disabled(self):
        self.preferences["enabled"] = False
        self.step(5)
        self.step(9, 11)
        self.assertNotIn("pending", self.preferences)
        self.notifications.async_create.assert_not_called()

    def test_cancel(self):
        self.step(5)
        self.step(1)
        self.step(13, 11)
        self.notifications.async_create.assert_not_called()


if __name__ == "__main__":
    unittest.main()
