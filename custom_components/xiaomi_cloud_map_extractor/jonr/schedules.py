"""Weekly schedules use Home Assistant local wall time, once per date."""
from datetime import timedelta


def due(plan, now):
    return (plan["enabled"] and now.weekday() in plan["days"]
            and plan["time"] == now.strftime("%H:%M")
            and plan.get("last", "")[:10] != now.date().isoformat())


def next_run(plan, now):
    if plan["enabled"]:
        for offset in range(8):
            day = now.date() + timedelta(days=offset)
            if day.weekday() not in plan["days"] or plan.get("last", "")[:10] == day.isoformat():
                continue
            stamp = f'{day} {plan["time"]}'
            if stamp >= now.strftime("%Y-%m-%d %H:%M"):
                return stamp
    return None


def blocked(status, disturb, hours, now):
    if status.fault != 0 or status.station_error_raw != 0:
        return "Gerätefehler"
    if status.raw_status not in (9, 13) or status.station_status_raw not in ("Charging", "Charged", "ChargeAsleep"):
        return "Nicht angedockt"
    if (status.battery or 0) < 20:
        return "Akku unter 20 %"
    if disturb != "off":
        if not hours or " - " not in hours:
            return "Ruhezeit unbekannt"
        start, end = hours.split(" - ")
        clock = now.strftime("%H:%M")
        if (start <= clock < end if start < end else clock >= start or clock < end):
            return "Ruhezeit"
    return None
