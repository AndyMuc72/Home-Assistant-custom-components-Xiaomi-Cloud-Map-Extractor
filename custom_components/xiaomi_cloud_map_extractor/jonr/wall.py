"""Restricted XTL wall trial. Never accept arbitrary MIoT payloads."""
import json
import math
import re
from collections import Counter


def corners(coords):
    if len(coords) == 2:
        (x,y),(r,b) = coords
        return [[x,y],[r,y],[r,b],[x,b]]
    return coords


def wall_request(data, map_id, frame, baseline, points, action="add", wall_id=None, kind="wall"):
    p = data.additional_parameters
    report = data._jonr_limit_report
    if (not re.fullmatch(r"[1-9][0-9]{0,8}", map_id) or map_id != p.get("jonr_map_id")
            or list(data._jonr_zone_frame) != frame or baseline != report["fields"]
            or any(baseline[k].get("status") not in ("ok", "empty")
                   or baseline[k].get("skipped") for k in ("4", "5"))):
        raise ValueError("Sperren oder Karte geändert. Editor neu öffnen.")
    areas = report["areas"]
    if kind not in ("wall","no_go","no_mop") or len(points) != (4 if kind=="wall" else 8):
        raise ValueError("Ungültige Sperre.")
    field = 5 if kind=="no_mop" else 4
    ids = [a["id"] for a in areas if a["field"] == field]
    aid = next((i for i in range(1, 26) if i not in ids), None)
    if (action == "add" and not aid) or len(ids) != len(set(ids)) or any(
            a["type"] not in (1, 2) or (a["type"] == 1 and len(a["points"]) != 2)
            for a in areas):
        raise ValueError("Sperrdaten nicht eindeutig oder keine freie ID.")
    identity = {"aid": aid}
    if action != "add":
        old = next((a for a in areas if a["kind"] == kind and a["id"] == wall_id), None)
        if not old or action not in ("mod", "del") or type(wall_id) is not int:
            raise ValueError("Keine eindeutige Sperre gefunden.")
        original = old["points"] if kind=="wall" else corners(old["points"])
        if action == "del" and points != sum(original, []):
            raise ValueError("Löschziel stimmt nicht mit Original überein.")
        identity = {"id": wall_id}
    if action != "del":
        validate_position(p, areas, points, kind)
    item = dict(type=1 if kind=="wall" else 2, mapId=int(map_id), action=action,
                isActive=action!="del", mode=2 if kind=="no_mop" else 1, **identity,
                point=",".join(map(str,points)))
    return json.dumps(dict(index=0,total=1,virtuaList=[item]),separators=(",",":"))


def validate_position(p, areas, points, kind):
    zone = kind != "wall"
    if zone:
        x,y,_,_,r,b,_,_ = points
        if points != [x,y,r,y,r,b,x,b] or min(abs(x-r),abs(y-b)) < 10:
            raise ValueError("Rechteck mit mindestens 0,5 m je Seite erforderlich.")
    else:
        x,y,r,b = points
    left,top,right,bottom = p["jonr_bounds"]
    length = math.hypot(r-x,b-y)
    extent = max(abs(x-r),abs(y-b)) if zone else length
    if (not 10 <= extent <= 120 or not left <= min(x,r) <= max(x,r) <= right
            or not top <= min(y,b) <= max(y,b) <= bottom):
        raise ValueError("Sperre innerhalb der Karte platzieren (0,5 bis 6 m).")
    dock = p.get("xtl_raw_charger_position") or {}
    u,v = dock.get("x"),dock.get("y")
    if not (isinstance(u,(int,float)) and isinstance(v,(int,float))
            and left <= u <= right and top-1 <= v <= bottom):
        raise ValueError("Aktuelle Stationsposition fehlt.")
    if zone:
        if math.hypot(max(min(x,r)-u,0,u-max(x,r)),max(min(y,b)-v,0,v-max(y,b))) < 20:
            raise ValueError("Mindestens 1 m Abstand zur Station einhalten.")
        if any(a["kind"] == kind and sorted(corners(a["points"])) == sorted(corners([[x,y],[r,b]]))
               for a in areas):
            raise ValueError("Diese Zone existiert bereits.")
        return
    t = min(1,max(0,((u-x)*(r-x)+(v-y)*(b-y))/length**2))
    if math.hypot(u-x-t*(r-x),v-y-t*(b-y)) < 20:
        raise ValueError("Mindestens 1 m Abstand zur Station einhalten.")
    if any(a["kind"] == "wall" and sorted(a["points"]) == sorted([[x,y],[r,b]]) for a in areas):
        raise ValueError("Diese Wand existiert bereits.")


def confirmed(before, after, points, action="add", wall_id=None, kind="wall"):
    if any(after["fields"][k]["status"] not in ("ok","empty") for k in ("4","5")):
        return False
    # Firmware may renumber walls after deletion or reverse their endpoints.
    def geometry(area):
        coords = area["points"] if area["kind"]=="wall" else corners(area["points"])
        return (area["kind"], tuple(sorted(map(tuple,coords))))

    expected = Counter(geometry(a) for a in before["areas"]
                       if not (action != "add" and a["kind"] == kind and a["id"] == wall_id))
    if action != "del":
        expected[(kind, tuple(sorted(zip(points[::2],points[1::2]))))] += 1
    return expected == Counter(geometry(a) for a in after["areas"])
