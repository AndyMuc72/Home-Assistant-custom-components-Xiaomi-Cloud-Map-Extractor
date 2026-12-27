import runpy
from pathlib import Path
from unittest.mock import Mock, call

stop = runpy.run_path(str(Path(__file__).parents[1] /
    "custom_components/xiaomi_cloud_map_extractor/jonr/stop.py"))["stop_actions"]


def test_stop():
    for raw, cycle, expected in [
        (18, "HotDry", [call.xtl_stop_dry_mop()]),
        ("18", "WindDry", [call.xtl_stop_dry_mop()]),
        (18, "WashMop", [call.xtl_stop_wash_mop()]),
        (18, "ClctDust", [call.xtl_stop_collect_dust()]),
        (7, "HotDry", [call.stop(), call.xtl_stop_dry_mop()]),
        (7, None, [call.stop()]),
    ]:
        device = Mock()
        device._batch_get.return_value = {device.core.status: raw, device.core.robot_status: cycle}
        stop(device)
        assert device.method_calls[1:] == expected
