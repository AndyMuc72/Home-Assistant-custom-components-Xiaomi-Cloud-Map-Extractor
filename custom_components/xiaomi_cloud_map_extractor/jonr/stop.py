"""Stop robot work and the current station cycle without changing presets."""

import time


def prepare_job(device, station=False):
    """Only replace work after observing a safe idle state."""
    core = device.core
    for attempt in range(13):
        data = device._batch_get([core.status, core.robot_status, core.fault, core.station_error])
        raw, cycle = data.get(core.status), data.get(core.robot_status)
        if data.get(core.fault) != 0 or data.get(core.station_error) != 0 or not cycle:
            raise ValueError("Gerätestatus nicht bestätigt")
        docked = raw in (9, 13) and cycle in ("Charging", "Charged", "ChargeAsleep")
        if docked or (not station and raw in (1, 16) and cycle in ("Idle", "None")):
            return
        if not attempt:
            if station and raw not in (9, 13, 18):
                raise ValueError("Zuerst andocken")
            if raw not in (1, 4, 5, 6, 7, 9, 10, 12, 13, 16, 18, 20, 21, 23):
                raise ValueError("Aktuellen Vorgang zuerst manuell beenden")
            stop_actions(device)
        time.sleep(0.5)
    raise ValueError("Stopp nicht bestätigt. Kein neuer Auftrag gestartet.")


def start_cycle(device, cycle):
    c = device.core
    data = device._batch_get([c.status, c.robot_status, c.fault, c.station_error])
    if str(data.get(c.status)) not in ("9", "13") or data.get(c.robot_status) not in (
        "Charging", "Charged", "ChargeAsleep"
    ):
        raise ValueError("Roboter nicht angedockt oder Station beschäftigt")
    if any(str(data.get(p)) != "0" for p in (c.fault, c.station_error)):
        raise ValueError("Gerätefehler oder Stationsstatus fehlt")
    actions = {"empty": device.xtl_collect_dust, "dry": device.xtl_dry_mop, "wash": device.xtl_wash_mop}
    actions[cycle]()


def stop_cycle(device, cycle):
    status = device.core.robot_status
    current = device._batch_get([status]).get(status)
    if {"HotDry": "dry", "WindDry": "dry", "WashMop": "wash", "ClctDust": "empty"}.get(current) != cycle:
        raise ValueError("Stationsvorgang nicht mehr aktiv")
    actions = {"empty": device.xtl_stop_collect_dust, "dry": device.xtl_stop_dry_mop,
               "wash": device.xtl_stop_wash_mop}
    actions[cycle]()


def stop_actions(device):
    core = device.core
    try:
        values = device._batch_get([core.status, core.robot_status])
    except Exception as exc:
        device.stop()
        raise RuntimeError("Stationsstatus nicht lesbar. Station prüfen.") from exc

    raw = str(values.get(core.status))
    cycle = values.get(core.robot_status)
    dock_stop = {
        "HotDry": device.xtl_stop_dry_mop,
        "WindDry": device.xtl_stop_dry_mop,
        "WashMop": device.xtl_stop_wash_mop,
        "ClctDust": device.xtl_stop_collect_dust,
    }.get(cycle)
    # Drying may continue while the robot is out cleaning.
    try:
        if not dock_stop or raw not in ("1", "9", "13", "16", "18"):
            device.stop()
    finally:
        if dock_stop:
            dock_stop()
    if raw == "18" and not dock_stop:
        raise RuntimeError("Stationsvorgang unbekannt. Station prüfen.")
