"""Allow only settings implemented by the XTL profile."""
from functools import partial

FLAGS = ("auto_drying", "mop_augment", "break_point", "disturb", "child_lock",
         "carpet_boost", "carpet_twice", "carpet_first")
SELECTS = ("mop_wash_freq", "drying_time", "dust_collection", "carpet_prefer", "voice_language")
SETTINGS = (*FLAGS, *SELECTS, "volume")


def choices(core, key):
    if key in FLAGS:
        return {"on": 1, "off": 0}
    if key in SELECTS:
        return getattr(core, key + "s", None) or {}
    if key == "volume":
        return {str(i): i for i in range(101)}
    return {}


def read_settings(status, core):
    result = {}
    for key in SETTINGS:
        raw = getattr(status, key + "_raw", None)
        result[key] = next((name for name, code in choices(core, key).items() if code == raw), None)
    return result


def setting_command(device, key, value):
    options = choices(device.core, key)
    if value not in options:
        raise ValueError("Ungültige JONR-Einstellung")
    if key in FLAGS:
        value = value == "on"
    elif key == "volume":
        value = int(value)
    return partial(getattr(device, "set_" + key), value)
