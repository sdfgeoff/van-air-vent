"""Installed printed parts used by the flow solver and its postprocessors."""

PART_NAMES = ("Curb", "Lid", "UpperRing", "FairingTip", "InternalMount", "ScreenGuard")


def installed_stls(folder):
    return [folder / f"{name}.stl" for name in PART_NAMES]
