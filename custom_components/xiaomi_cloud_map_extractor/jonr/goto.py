"""Short-lived, supervised zone clean. No native navigation command."""
import math
import time

READY = (1, 9, 13, 16)


def code(value):
    if isinstance(value, str) and value.strip().isdecimal():
        return int(value)
    return value if type(value) is int else None


def distance(info, target, map_id, now):
    if not info or info[4] != map_id:
        raise ValueError("Karte gewechselt")
    if now - info[0] > 15:
        raise ValueError(f"Letzte Karte vor {int(now-info[0])} s, keine frische Position")
    pos = info[5]
    if not isinstance(pos, dict):
        raise ValueError("Xiaomi liefert keine Position")
    try:
        x, y = float(pos["x"]), float(pos["y"])
    except (KeyError, TypeError, ValueError):
        raise ValueError("Positionskoordinaten fehlen") from None
    l, t, r, b = info[1]
    if not (l <= x <= r and t-1 <= y <= b) or (x == y == 0):
        raise ValueError("Position außerhalb der Karte oder ungültig")
    return math.dist((x, y), target)


class Trip:
    def __init__(self, device, target, map_id):
        self.device = device
        self.target = target
        self.map_id = map_id
        self.saved = {}
        self.started = None
        self.seen = False
        self.foreign = False

    def read(self):
        c = self.device.core
        props = [c.status, c.clean_type_status, c.fault, c.mode, c.fan_speed]
        raw = self.device._batch_get(props)
        return {p: code(raw.get(p)) for p in props}

    def ready_values(self):
        c = self.device.core
        for attempt in range(3):
            values = self.read()
            status, fault = values[c.status], values[c.fault]
            if fault not in (0, None):
                raise ValueError(f"Gerätefehler {fault} (Status {status})")
            if status in READY and fault == 0:
                return values
            if status not in (None, 2, 3, 18, *READY) or attempt == 2:
                break
            time.sleep(.5)
        if status is None or fault is None:
            raise ValueError(f"Gerätedaten unvollständig (Status {status}, Fehler {fault})")
        reason = {2: "Roboter beschäftigt", 3: "Startverzögerung", 11: "Zwischenladung",
                  17: "Ortung läuft", 18: "Station arbeitet"}.get(status, "Roboter nicht bereit")
        raise ValueError(f"{reason} (Status {status}, Auftrag {values[c.clean_type_status]})")

    def begin(self, info):
        c = self.device.core
        d = distance(info, self.target, self.map_id, time.monotonic())
        if d <= 6:
            raise ValueError("Ziel bereits erreicht")
        x, y = self.target
        l, t, r, b = info[1]
        # 12 grid cells = 60 cm. Never extend the rectangle beyond the map.
        if not (l+6 <= x <= r-6 and t+6 <= y <= b-6):
            raise ValueError("Ziel zu nah am Kartenrand")
        values = self.ready_values()
        for prop, presets, setter, wanted in (
            (c.mode, c.modes, self.device.set_mode, "sweep"),
            (c.fan_speed, c.fan_speeds, self.device.set_fan_speed, "quiet"),
        ):
            previous = next((k for k,v in presets.items() if v == values.get(prop)), None)
            if previous is None:
                raise ValueError("Einstellungen nicht lesbar")
            self.saved[prop] = (setter, previous, presets[wanted])
        for prop, (setter, _, wanted) in self.saved.items():
            if self.ready_values().get(prop) != wanted:
                setter("sweep" if prop == c.mode else "quiet")
        for _ in range(5):
            values = self.ready_values()
            if all(values.get(p) == config[2] for p,config in self.saved.items()):
                self.started = time.monotonic()
                self.device.start_zone_clean([(x-6,y-6,x+6,y+6)])
                return
            time.sleep(.4)
        raise ValueError("Saugen und leise Stufe nicht bestätigt")

    def check(self, info):
        c = self.device.core
        values = self.read()
        status, task = values.get(c.status), values.get(c.clean_type_status)
        elapsed = time.monotonic() - self.started
        if status in READY and self.seen:
            return "Fahrt beendet"
        if status == 7 and task in (11, 13):
            self.seen = True
        elif status == 7 and task in (None, 0, 1) and elapsed >= 20:
            return "Zonenstatus fehlt"
        elif status not in (*READY, 17) and task not in (None, 0, 1, 11, 13):
            self.foreign = True
            return "Auftrag gewechselt"
        elif status not in (*READY, 17, 7, None):
            return "Fahrt unterbrochen"
        if elapsed >= 300:
            return "Zeitlimit erreicht"
        if not self.seen and elapsed >= 20:
            return "Start nicht bestätigt"
        if values.get(c.fault) != 0:
            return "Gerätefehler"
        if not info or info[4] != self.map_id:
            return "Karte gewechselt"
        try:
            d = distance(info, self.target, self.map_id, time.monotonic())
        except ValueError as exc:
            return str(exc)
        if self.seen and info[0] > self.started and d <= 6:
            return "Zielbereich erreicht"
        return None

    def finish(self):
        if self.foreign or not self.saved:
            return
        c = self.device.core
        try:
            values = self.read()
        except Exception:
            if self.started is not None:
                self.device.stop()
            raise
        if self.started is not None and (values.get(c.status) not in READY or not self.seen):
            if values.get(c.clean_type_status) not in (None, 0, 1, 11, 12, 13):
                raise RuntimeError("Auftrag unklar, Roboter prüfen")
            self.device.stop()
            for _ in range(5):
                time.sleep(.5)
                values = self.read()
                if values.get(c.status) in READY:
                    break
        if values.get(c.status) not in READY:
            raise RuntimeError("Stopp nicht bestätigt")
        for prop, (setter, previous, wanted) in self.saved.items():
            if values.get(prop) == wanted:
                setter(previous)
