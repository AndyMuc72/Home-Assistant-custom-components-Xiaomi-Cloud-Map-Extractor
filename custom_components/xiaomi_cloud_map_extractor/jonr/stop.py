"""Stop robot work and the current station cycle without changing presets."""


def stop_actions(device, stop_robot=True):
    core = device.core
    try:
        values = device._batch_get([core.status, core.robot_status])
    except Exception as exc:
        if stop_robot:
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
        if stop_robot and (not dock_stop or raw not in ("1", "9", "13", "16", "18")):
            device.stop()
    finally:
        if dock_stop:
            dock_stop()
    if raw == "18" and not dock_stop:
        raise RuntimeError("Stationsvorgang unbekannt. Station prüfen.")
