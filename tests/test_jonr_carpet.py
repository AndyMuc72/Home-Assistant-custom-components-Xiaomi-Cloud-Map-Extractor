import runpy
import unittest
from pathlib import Path
from unittest.mock import Mock


class CarpetControls(unittest.TestCase):
    def test_switches(self):
        module = runpy.run_path(str(Path(__file__).resolve().parents[1] /
                                    "custom_components/xiaomi_cloud_map_extractor/jonr/settings.py"))
        device = Mock()
        device.core = object()
        for key in ("carpet_first", "carpet_twice", "carpet_boost"):
            for raw, value in ((1, "on"), (0, "off"), (None, None)):
                status = type("Status", (), {key + "_raw": raw})()
                self.assertEqual(module["read_settings"](status, device.core)[key], value)
                if value:
                    module["setting_command"](device, key, value)()
                    getattr(device, "set_" + key).assert_called_with(bool(raw))
            with self.assertRaises(ValueError):
                module["setting_command"](device, key, "invalid")
