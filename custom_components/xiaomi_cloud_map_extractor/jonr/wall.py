"""Restricted XTL wall trial. Never accept arbitrary MIoT payloads."""
import json
import math
import re


def wall_request(data, map_id, frame, baseline, points):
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
    if not aid or len(ids) != len(set(ids)) or any(
            a["type"] not in (1, 2) or (a["type"] == 1 and len(a["points"]) != 2)
            for a in areas):
        raise ValueError("Sperrdaten nicht eindeutig oder keine freie ID.")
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
    item = dict(type=1, mapId=int(map_id), action="add", isActive=True, aid=aid,
                mode=1, point=",".join(map(str,points)))
    return json.dumps(dict(index=0,total=1,virtuaList=[item]),separators=(",",":"))


def confirmed(before, after, points):
    if any(after["fields"][k]["status"] not in ("ok","empty") for k in ("4","5")):
        return False
    remaining = list(after["areas"])
    for area in before["areas"]:
        if area not in remaining:
            return False
        remaining.remove(area)
    return (len(remaining)==1 and remaining[0]["kind"]=="wall"
            and sorted(remaining[0]["points"])==sorted([points[:2],points[2:]]))
