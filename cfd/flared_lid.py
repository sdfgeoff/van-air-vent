"""Compare a flared skirt with the full round crown it was derived from."""

from full_round import horizontal_top, profiles
from lid_study import out, over_lid, runs, vertical
from results import metrics

cases = [
    ("Full round · vertical skirt", runs / "lid-full"),
    ("Full round · 18° flare", runs / "lid-flare"),
]

if __name__ == "__main__":
    profiles(cases, out / "Vent-flare-profiles.png")
    horizontal_top(cases, out / "Vent-flare-horizontal.png")
    vertical(cases, out / "Vent-flare-vertical.png")
    for name, folder in cases:
        for directory in (folder, folder.with_name(folder.name + "-coarse")):
            roof = metrics(directory, "wind100")["Qroof"]
            print(
                directory,
                "over-lid and net roof m³/h",
                float(over_lid(directory)),
                roof,
            )
