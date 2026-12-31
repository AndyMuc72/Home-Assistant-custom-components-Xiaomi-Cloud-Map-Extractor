import runpy
import unittest
from pathlib import Path

remember = runpy.run_path(str(Path(__file__).parents[1] /
    "custom_components/xiaomi_cloud_map_extractor/jonr/positions.py"))["remember_position"]


class History(unittest.TestCase):
    def test_map_change(self):
        history = {}
        for i in range(7):
            remember(history, 1, dict(vacuum_position_source="map", vacuum_position=dict(x=i, y=8)), i)
        remember(history, 2, dict(vacuum_position_source="map", vacuum_position=dict(x=1, y=2)), 8)
        self.assertEqual([p["x"] for p in history["1"]], [6, 5, 4, 3, 2])
        self.assertEqual(history["2"][0]["seen"], 8)

    def test_no_fallback(self):
        history = {}
        for source in ("last_known", "unavailable"):
            remember(history, 1, dict(vacuum_position_source=source), 8)
        self.assertFalse(history)
