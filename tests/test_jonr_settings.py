import runpy
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

module = runpy.run_path(str(Path(__file__).parents[1] /
    "custom_components/xiaomi_cloud_map_extractor/jonr/settings.py"))


def test_settings():
    device = Mock()
    device.core = SimpleNamespace(drying_times={"120": 120}, carpet_prefers={"adaptive": 0})
    values = module["read_settings"](SimpleNamespace(auto_drying_raw=0, drying_time_raw=120,
        carpet_prefer_raw=0, volume_raw=61), device.core)
    assert values["auto_drying"] == "off" and values["child_lock"] is None
    assert values["volume"] == "61" and values["carpet_prefer"] == "adaptive"
    command = module["setting_command"]
    for key, value, arg in [("drying_time", "120", "120"), ("auto_drying", "off", False),
                            ("volume", "61", 61)]:
        command(device, key, value)()
        getattr(device, "set_"+key).assert_called_once_with(arg)
    for key, value in [("volume", "101"), ("child_lock", "yes"), ("start", "on")]:
        try:
            command(device, key, value)
        except ValueError:
            continue
        raise AssertionError(key)
