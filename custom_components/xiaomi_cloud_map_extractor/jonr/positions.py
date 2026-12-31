"""Per-coordinator display fallback; never write cached positions to map telemetry."""
from math import isfinite


def remember_position(history, map_id, positions, seen):
    """Keep immutable snapshots separate from live navigation data."""
    key = str(map_id)
    if key in ("", "None", "0", "-1") or positions.get("vacuum_position_source") != "map":
        return
    point = positions["vacuum_position"]
    previous = history.pop(key, [])
    entries = [p for p in previous if (p["x"], p["y"]) != (point["x"], point["y"])]
    history[key] = [dict(point, seen=seen), *entries[:4]]
    if len(history) > 8:
        del history[next(iter(history))]


def display_positions(data, cache, now, sleeping):
    p = data.additional_parameters
    bounds = p["jonr_bounds"]
    key = (p.get("jonr_map_id"), bounds, getattr(data, "_jonr_zone_frame", None), data.image.data.size)
    if key != cache.get("key") or key[0] in (None, "", "None"):
        cache.clear()
        cache["key"] = key
    result = {}
    for name, anchor, ttl in (("vacuum_position", "_robot_anchor", 900), ("charger", "_dock_anchor", 86400)):
        raw = p.get("xtl_raw_charger_position" if name == "charger" else "xtl_raw_vacuum_position")
        point = getattr(data, anchor, None)
        try:
            x, y = float(raw["x"]), float(raw["y"])
            valid = isfinite(x) and isfinite(y) and (x or y) and (
                bounds[0] <= x <= bounds[2] and bounds[1]-1 <= y <= bounds[3])
        except (TypeError, KeyError, ValueError, IndexError):
            valid = False
        if valid:
            coords = {"x": x, "y": y}
            cache[name] = (now, coords, point)
            result[name] = coords
            result[name+"_source"] = "map"
        elif name in cache and now-cache[name][0] <= ttl and (name == "charger" or sleeping):
            _, result[name], point = cache[name]
            result[name+"_source"] = "last_known"
            result[anchor] = point
        else:
            result[name] = None
            result[name+"_source"] = "unavailable"
    return result
