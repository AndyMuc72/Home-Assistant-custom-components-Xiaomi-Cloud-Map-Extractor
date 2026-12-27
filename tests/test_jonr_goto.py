import runpy
from pathlib import Path
from types import SimpleNamespace
from time import monotonic
from unittest.mock import patch

Trip = runpy.run_path(str(Path(__file__).parents[1] /
    "custom_components/xiaomi_cloud_map_extractor/jonr/goto.py"))["Trip"]


class Device:
    core = SimpleNamespace(status="s", fault="f", clean_type_status="t", mode="m", fan_speed="v",
                           modes={"sweep": 1, "mop": 2}, fan_speeds={"quiet": 0, "strong": 2})

    def __init__(self):
        self.data = dict(s=13, f=0, t=1, m=2, v=2)
        self.stopped = False

    def _batch_get(self, props):
        return dict(self.data)

    def set_mode(self, name):
        self.data["m"] = self.core.modes[name]

    def set_fan_speed(self, name):
        self.data["v"] = self.core.fan_speeds[name]

    def start_zone_clean(self, zones):
        assert zones == [(34, 34, 46, 46)]
        assert self.data["m"] == 1 and self.data["v"] == 0
        self.data.update(s=7, t=11)

    def stop(self):
        self.stopped = True
        self.data.update(s=1, t=1)


def frame(x=10):
    return (monotonic(), (0,0,100,100), {}, None, "A", {"x": x, "y": 40})


def test_goto():
    for reason in ("arrival", "stale", "timeout", "switch", "cancel"):
        device = Device()
        trip = Trip(device, (40,40), "A")
        trip.begin(frame())
        assert trip.check(frame()) is None
        if reason == "arrival":
            assert trip.check((trip.started,*frame(34)[1:])) is None
            trip.started -= 1
            assert trip.check(frame(34)) == "Zielbereich erreicht"
        if reason == "stale":
            assert trip.check((0,*frame()[1:])) == "Position fehlt oder veraltet"
        if reason == "timeout":
            trip.started -= 301
            assert trip.check(frame()) == "Zeitlimit erreicht"
        if reason == "switch":
            device.data.update(t=8)
            assert trip.check(frame()) == "Auftrag gewechselt"
        with patch("time.sleep"):
            trip.finish()
        assert device.stopped == (reason != "switch")
        if device.stopped:
            assert device.data["m"] == device.data["v"] == 2
