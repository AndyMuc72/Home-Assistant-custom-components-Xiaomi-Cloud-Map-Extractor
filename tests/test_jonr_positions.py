import runpy
from pathlib import Path
from types import SimpleNamespace

display = runpy.run_path(str(Path(__file__).parents[1] /
    "custom_components/xiaomi_cloud_map_extractor/jonr/positions.py"))["display_positions"]


def test_positions():
    params = dict(jonr_map_id="1", jonr_bounds=(337,188,578,463),
                  xtl_raw_vacuum_position={"x":400,"y":250}, xtl_raw_charger_position={"x":401,"y":258})
    data = SimpleNamespace(additional_parameters=params, image=SimpleNamespace(data=SimpleNamespace(size=(242,276))),
                           _robot_anchor=(1,2,3,4), _dock_anchor=(4,5,6,7))
    cache = {}
    assert display(data,cache,1,False)["vacuum_position_source"] == "map"
    del data._robot_anchor, data._dock_anchor
    params.pop("xtl_raw_vacuum_position")
    params.pop("xtl_raw_charger_position")
    result = display(data,cache,2,True)
    assert result["charger_source"] == result["vacuum_position_source"] == "last_known"
    assert "xtl_raw_vacuum_position" not in params
    assert display(data,cache,3,False)["vacuum_position"] is None
    assert display(data,cache,902,True)["vacuum_position"] is None
    params["jonr_map_id"]="2"
    assert display(data,cache,903,True)["charger"] is None
