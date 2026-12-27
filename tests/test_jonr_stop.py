import runpy
from pathlib import Path
from unittest.mock import Mock, call

stop = runpy.run_path(str(Path(__file__).parents[1] /
    "custom_components/xiaomi_cloud_map_extractor/jonr/stop.py"))["stop_actions"]


def test_start_station():
    start = runpy.run_path(str(Path(__file__).parents[1] /
        "custom_components/xiaomi_cloud_map_extractor/jonr/stop.py"))["start_cycle"]
    device = Mock()
    c = device.core
    data = {c.status: 13, c.robot_status: "ChargeAsleep", c.fault: 0, c.station_error: 0}
    device._batch_get.return_value = data
    for key, action in [("empty", call.xtl_collect_dust()), ("dry", call.xtl_dry_mop()),
                        ("wash", call.xtl_wash_mop())]:
        start(device, key)
        assert device.method_calls[-1] == action
    for raw, station in [(18, "HotDry"), (7, "Charging"), (13, "WashMop")]:
        data.update({c.status: raw, c.robot_status: station})
        try:
            start(device, "wash")
        except ValueError:
            continue
        raise AssertionError(station)


def test_targeted_station_stop():
    stop_cycle = runpy.run_path(str(Path(__file__).parents[1] /
        "custom_components/xiaomi_cloud_map_extractor/jonr/stop.py"))["stop_cycle"]
    for status, key, expected in [
        ("HotDry", "dry", call.xtl_stop_dry_mop()),
        ("WindDry", "dry", call.xtl_stop_dry_mop()),
        ("WashMop", "wash", call.xtl_stop_wash_mop()),
        ("ClctDust", "empty", call.xtl_stop_collect_dust()),
    ]:
        device = Mock()
        device._batch_get.return_value = {device.core.robot_status: status}
        stop_cycle(device, key)
        assert device.method_calls[1:] == [expected]
        device._batch_get.return_value = {device.core.robot_status: "Charged"}
        try:
            stop_cycle(device, key)
        except ValueError:
            assert len(device.method_calls) == 3
        else:
            raise AssertionError(status)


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
