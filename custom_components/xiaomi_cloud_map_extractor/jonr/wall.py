"""Restricted XTL wall trial. Never accept arbitrary MIoT payloads."""
import json
import math
import re
from collections import Counter


def wall_request(data, map_id, frame, baseline, points, action="add", wall_id=None):
    p = data.additional_parameters
    report = data._jonr_limit_report
    if (not re.fullmatch(r"[1-9][0-9]{0,8}", map_id) or map_id != p.get("jonr_map_id")
            or list(data._jonr_zone_frame) != frame or baseline != report["fields"]
            or any(baseline[k].get("status") not in ("ok", "empty")
                   or baseline[k].get("skipped") for k in ("4", "5"))):
        raise ValueError("Sperren oder Karte geändert. Editor neu öffnen.")
    areas = report["areas"]
    ids = [a["id"] for a in areas if a["field"] == 4]
    aid = next((i for i in range(1, 26) if i not in ids), None)
    if (action == "add" and not aid) or len(ids) != len(set(ids)) or any(
            a["type"] not in (1, 2) or (a["type"] == 1 and len(a["points"]) != 2)
            for a in areas):
        raise ValueError("Sperrdaten nicht eindeutig oder keine freie ID.")
    identity = {"aid": aid}
    if action != "add":
        old = next((a for a in areas if a["kind"] == "wall" and a["id"] == wall_id), None)
        if not old or action not in ("mod", "del") or type(wall_id) is not int:
            raise ValueError("Keine eindeutige virtuelle Wand gefunden.")
        if action == "del" and points != old["points"][0] + old["points"][1]:
            raise ValueError("Löschziel stimmt nicht mit Original überein.")
        identity = {"id": wall_id}
    if action != "del":
        validate_position(p, areas, points)
    item = dict(type=1, mapId=int(map_id), action=action, isActive=action!="del", **identity,
                mode=1, point=",".join(map(str,points)))
    return json.dumps(dict(index=0,total=1,virtuaList=[item]),separators=(",",":"))


def validate_position(p, areas, points):
    x,y,r,b = points
    left,top,right,bottom = p["jonr_bounds"]
    length = math.hypot(r-x,b-y)
    if (not 10 <= length <= 120 or not left <= min(x,r) <= max(x,r) <= right
            or not top <= min(y,b) <= max(y,b) <= bottom):
        raise ValueError("Testwand innerhalb der Karte platzieren (0,5 bis 6 m).")
    dock = p.get("xtl_raw_charger_position") or {}
    u,v = dock.get("x"),dock.get("y")
    if not (isinstance(u,(int,float)) and isinstance(v,(int,float))
            and left <= u <= right and top-1 <= v <= bottom):
        raise ValueError("Aktuelle Stationsposition fehlt.")
    t = min(1,max(0,((u-x)*(r-x)+(v-y)*(b-y))/length**2))
    if math.hypot(u-x-t*(r-x),v-y-t*(b-y)) < 20:
        raise ValueError("Mindestens 1 m Abstand zur Station einhalten.")
    if any(a["kind"] == "wall" and sorted(a["points"]) == sorted([[x,y],[r,b]]) for a in areas):
        raise ValueError("Diese Wand existiert bereits.")


def confirmed(before, after, points, action="add", wall_id=None):
    if any(after["fields"][k]["status"] not in ("ok","empty") for k in ("4","5")):
        return False
    # Firmware may renumber walls after deletion or reverse their endpoints.
    def geometry(area):
        coords = tuple(map(tuple, area["points"]))
        if area["kind"] == "wall":
            return ("wall", tuple(sorted(coords)))
        return (area["kind"], area["id"], coords)

    expected = Counter(geometry(a) for a in before["areas"]
                       if not (action != "add" and a["kind"] == "wall" and a["id"] == wall_id))
    if action != "del":
        expected[("wall", tuple(sorted((tuple(points[:2]), tuple(points[2:])))))] += 1
    return expected == Counter(geometry(a) for a in after["areas"])
