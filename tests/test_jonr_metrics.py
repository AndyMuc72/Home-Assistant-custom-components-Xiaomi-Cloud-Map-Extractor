import runpy
from pathlib import Path
from types import SimpleNamespace

metrics = runpy.run_path(str(Path(__file__).parents[1] /
    "custom_components/xiaomi_cloud_map_extractor/jonr/telemetry.py"))
room_at = metrics["room_at"]
Telemetry = metrics["Telemetry"]


def test_grid():
    grid = bytes([3, 4, 5, 0, 6, 7])
    assert room_at(grid, 3, 2, {"x": 11, "y": 20}, 10, 20) == 6
    assert room_at(grid, 3, 2, {"x": 12, "y": 21}, 10, 20) == 5
    for pos in (None, {"x": 10, "y": 20}, {"x": 9, "y": 21}):
        assert room_at(grid, 3, 2, pos, 10, 20) is None


def test_visit():
    t = Telemetry({3: "Bad"}, 80)
    state = SimpleNamespace(activity="cleaning", clean_area=22, clean_time=1500,
                            station_status_raw=None)
    info = (0, (), {"3": "3"}, 3)
    first = t.update(state, info, 0)
    assert first["current_room_name"] == "Bad"
    assert first["clean_time_label"] == "25 min"
    assert first["cleaning_progress"] == 28
    assert t.update(state, info, 60)["current_room_duration"] == 60
    assert t.update(state, (*info[:3], 4), 90)["current_room_duration"] == 0
    assert t.update(state, info, 121)["current_room_id"] is None
    state.activity = "docked"
    state.station_status_raw = "ChargeAsleep"
    final = t.update(state, None, 150)
    assert final["station_status_de"] == "Ruhemodus"
    assert final["current_room_duration"] is final["cleaning_progress"] is None
    assert Telemetry({}, None).update(state, None, 150)["clean_time_minutes"] == 25
