import base64
import runpy
from pathlib import Path

decode = runpy.run_path(str(Path(__file__).resolve().parents[1] /
    "custom_components/xiaomi_cloud_map_extractor/jonr/limits.py"))["decode_limits"]


def encoded(text):
    return base64.b64encode(text.encode()).decode()


def test_seven_limits():
    raw = ";".join(f"{n},{1 if n < 4 else 2},340,200,460,201" for n in range(1,7))
    overlays, report = decode([None]*4 + [encoded(raw), encoded("7,2,350,230,400,250;")])
    assert report["counts"] == {"wall": 3, "no_go": 3, "no_mop": 1}
    assert report["fields"]["4"]["raw"] == raw
    assert report["areas"][-1]["id"] == 7
    assert overlays[-1] == ("mop", [(350,230),(400,250)])


def test_missing_or_invalid():
    _, report = decode([None]*4 + [""])
    assert report["fields"]["4"]["status"] == "empty"
    assert report["fields"]["5"]["status"] == "missing"
    overlays, report = decode([None]*4 + ["???",encoded("bad;3,2,1,2,3,4")])
    assert report["fields"]["4"]["status"] == "invalid"
    assert report["fields"]["5"] == {"status":"partial","skipped":1}
    assert len(overlays) == 1
