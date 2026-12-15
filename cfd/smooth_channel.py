"""Render CAD sections with the mean wind field sampled on its native lattice."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D
from vtkmodules.vtkIOGeometry import vtkSTLReader

from channel_results import outline
from horizontal_slice import horizontal

out = Path("results")
old = Path("runs/channel-surface")
new = Path("runs/smooth-surface")


def profiles():
    fig, ax = plt.subplots(figsize=(8.5, 4.8), layout="constrained")
    ax.add_collection(
        LineCollection(
            outline(new / "Curb.stl", 16.8), colors="#087a66", linewidths=2.3
        )
    )
    ax.add_collection(
        LineCollection(outline(new / "Lid.stl", 16.8), colors="#263c49", linewidths=2)
    )
    ax.axhline(11.5, ls=":", color="#547b9d")
    ax.text(-80.5, 11.72, "Lid bottom  11.5 mm", color="#446580", fontsize=9)
    ax.set(
        xlim=(-85.8, -59),
        ylim=(1.3, 18.5),
        aspect="equal",
        xlabel="Along roof (mm)",
        ylabel="Height above roof (mm)",
        title="Windward section through the two channel profiles",
    )
    # Use joined segments for the dashed contour so the dash period is continuous.
    from vtkmodules.vtkCommonDataModel import vtkPlane
    from vtkmodules.vtkFiltersCore import vtkCutter, vtkStripper

    read = vtkSTLReader()
    read.SetFileName(str(old / "Curb.stl"))
    plane = vtkPlane()
    plane.SetNormal(1, 0, 0)
    plane.SetOrigin(16.8, 0, 0)
    cut = vtkCutter()
    cut.SetCutFunction(plane)
    cut.SetInputConnection(read.GetOutputPort())
    join = vtkStripper()
    join.SetInputConnection(cut.GetOutputPort())
    join.Update()
    poly = join.GetOutput()
    for i in range(poly.GetNumberOfCells()):
        cell = poly.GetCell(i)
        line = np.array(
            [poly.GetPoint(cell.GetPointId(j)) for j in range(cell.GetNumberOfPoints())]
        )
        ax.plot(line[:, 1], line[:, 2], ls="--", color="#ac4b2a", lw=1.3)
    ax.legend(
        handles=[
            Line2D([], [], color="#087a66", lw=2.3, label="Blended channel"),
            Line2D([], [], ls="--", color="#ac4b2a", label="Previous channel"),
        ],
        loc="upper right",
    )
    fig.savefig(out / "Vent-curb-blends.png", dpi=175)
    plt.close(fig)


if __name__ == "__main__":
    profiles()
    horizontal(
        [
            ("Revision W", Path("runs/w-surface")),
            ("Previous channel", old),
            ("Blended channel", new),
        ],
        out / "Vent-horizontal-CAD.png",
    )
