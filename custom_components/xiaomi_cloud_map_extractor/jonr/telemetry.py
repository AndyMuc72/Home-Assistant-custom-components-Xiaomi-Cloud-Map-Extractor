"""JONR room and session metrics. Times are measured in seconds unless noted."""

from math import ceil

ACTIVITY = {
    "cleaning": "Reinigung", "returning": "Rückfahrt", "docked": "Angedockt",
    "idle": "Bereit", "paused": "Pausiert", "error": "Fehler",
    "localizing": "Ortung",
}
STATION = {
    "ChargeAsleep": "Ruhemodus", "Charging": "Laden", "Charged": "Geladen",
    "WashMop": "Moppwäsche", "HotDry": "Heißtrocknen", "WindDry": "Trocknen",
    "ClctDust": "Absaugen",
}


def room_at(grid, width, height, position, left, top):
    if not position or position.get("x") is None or position.get("y") is None:
        return None
    col = round(float(position["x"])) - left
    row = round(float(position["y"])) - top
    if not (0 <= col < width and 0 <= row < height):
        return None
    # XTL stores the bottom scanline first. Read before trim/rotation.
    cell = grid[(height - 1 - row) * width + col]
    return cell if 3 <= cell <= 63 else None


class Telemetry:
    def __init__(self, names, target):
        self.names = {str(k): v for k, v in names.items()}
        self.target = target
        self.visit = None
        self._drying = None
        self._dry_start = None

    def _dry_minutes(self, status, now):
        # A first sample during drying does not establish a start time.
        if status.station_status_raw:
            drying = status.station_status_raw in ("HotDry", "WindDry")
            if not drying:
                self._dry_start = None
            elif self._drying is False:
                self._dry_start = now
            self._drying = drying
        duration = getattr(status, "drying_time_raw", None)
        if self._dry_start is not None and duration in (120, 180, 240):
            remaining = ceil(duration - (now - self._dry_start) / 60)
            if remaining > 0:
                return remaining
        return None

    def update(self, status, info, now):
        active = status.activity == "cleaning"
        room = info[3] if info and now - info[0] <= 120 else None
        names = {**(info[2] if info else {}), **self.names}
        name = names.get(str(room)) if room is not None else None
        if room is not None and (not name or name == str(room)):
            name = f"Raum {room}"
        if not active or room is None:
            self.visit = None
        elif not self.visit or self.visit[0] != room:
            self.visit = (room, now)
        seconds = int(now - self.visit[1]) if self.visit else None
        minutes = round(status.clean_time / 60, 1) if status.clean_time is not None else None
        progress = None
        if active and self.target and status.clean_area is not None:
            progress = min(100, max(0, round(100 * status.clean_area / self.target)))
        return {
            "current_room_id": room,
            "drying_minutes_estimated": self._dry_minutes(status, now),
            "current_room_name": name,
            "current_room_duration": seconds,
            "room_label": f"Raum {room}" if room is not None else "Raum: –",
            "room_time_label": f"Seit {seconds // 60} min" if seconds is not None else "–",
            "clean_time_minutes": minutes,
            "clean_time_label": f"{minutes:g} min".replace(".", ",") if minutes is not None else "–",
            "status_de": ACTIVITY.get(status.activity, "Unbekannt"),
            "station_status_de": STATION.get(status.station_status_raw, "–"),
            "cleaning_progress": progress,
            "progress_label": f"Ca. {progress} %" if progress is not None else "–",
        }
