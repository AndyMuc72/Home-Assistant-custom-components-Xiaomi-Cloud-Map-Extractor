from io import BytesIO
from pathlib import Path
from runpy import run_path
from types import SimpleNamespace

from PIL import Image, ImageDraw

labels = run_path(str(Path(__file__).parents[1] /
                      "custom_components/xiaomi_cloud_map_extractor/jonr/labels.py"))


def test_merged_rooms():
    mask = Image.new("L", (400, 180))
    ids = set(range(3, 18)) - {4, 15}
    for i, rid in enumerate(sorted(ids)):
        x, y = i % 5 * 80, i // 5 * 60
        mask.paste(rid, (x, y, x+80, y+60))
    ImageDraw.Draw(mask).rectangle((20, 20, 79, 59), fill=0)
    for angle in (0, 90, 180, 270):
        rotated = mask.rotate(angle, expand=True)
        boxes = labels["rectangles"](rotated)
        assert set(boxes) == ids
        for rid, box in boxes.items():
            assert rotated.crop(box).getextrema() == (rid, rid)


def test_dining_room_pin_stays_fixed():
    room = Image.new("L", (120, 60), 7)
    data = SimpleNamespace(image=SimpleNamespace(data=Image.new("RGB", room.size)),
                           _jonr_room_mask=room, _dock_anchor=(0, 0, 6, 4))
    for x in (10, 30, 50, 80, None):
        data._jonr_mask = room.copy()
        if x is not None:
            ImageDraw.Draw(data._jonr_mask).ellipse((x-8, 22, x+8, 38), fill=0)
        labels["annotate"](data, {"interactive": True}, {}, x is not None, x is None)
        assert data._jonr_points == {"7": [50, 50]}


def test_highlight():
    data = SimpleNamespace(image=SimpleNamespace(data=Image.new("RGB", (200, 80))),
                           _jonr_mask=Image.new("L", (200, 80), 11),
                           additional_parameters={"jonr_room": 11, "jonr_rooms": {"11": "Küche"}})
    def colors(options, active):
        png = labels["annotate"](data, options, {}, active)
        return {color for _, color in Image.open(BytesIO(png)).getcolors(16000)}
    assert (255, 219, 88) in colors({}, True)
    assert (255, 219, 88) not in colors({}, False)
    assert (255, 219, 88) not in colors({"highlight_current_room": False}, True)
    assert colors({"enabled": False}, True) == {(0, 0, 0)}
    assert colors({"interactive": True}, True) == {(0, 0, 0)}
    assert colors({"interactive": True}, False) == {(0, 0, 0)}
    assert (18, 52, 86) in colors({"background_color": "#123456", "font_size": 6}, False)
    assert (18, 52, 86) in colors({"highlight_color": "#123456"}, True)
    assert colors({"color": "#ff0000"}, False) != colors({}, False)
    data._dock_anchor = (0, 0, 8, 6)
    png = labels["annotate"](data, {"enabled": False}, {}, False, True)
    assert Image.open(BytesIO(png)).getpixel((100, 53)) == (255, 255, 255)
    data._robot_anchor = (-60, 0, 6, 0)
    camera = labels["annotate"](data, {"interactive": False}, {}, False, True)
    assert camera != data._jonr_clean_png
    assert data._jonr_clean_png == png
    moving = labels["annotate"](data, {"interactive": True}, {}, True, False)
    assert Image.open(BytesIO(moving)).getpixel((40, 40)) != (0, 0, 0)
    del data._robot_anchor
    assert colors({"enabled": False}, True) == {(0, 0, 0)}
