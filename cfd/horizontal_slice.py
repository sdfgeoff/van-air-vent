"""Draw the CAD fluid boundary independently of the simulation grid spacing."""

import matplotlib.pyplot as plt
import numpy as np
from scipy.ndimage import map_coordinates
from vtkmodules.util.numpy_support import vtk_to_numpy
from vtkmodules.vtkImagingStencil import (
    vtkImageStencilToImage,
    vtkPolyDataToImageStencil,
)
from vtkmodules.vtkIOGeometry import vtkSTLReader

from case_parts import installed_stls
from results import load


def solid_section(folder, x, y, z):
    solid = np.zeros((len(y), len(x)), dtype=bool)
    for part in installed_stls(folder):
        read = vtkSTLReader()
        read.SetFileName(str(part))
        stencil = vtkPolyDataToImageStencil()
        stencil.SetInputConnection(read.GetOutputPort())
        stencil.SetOutputOrigin(x[0], y[0], z)
        stencil.SetOutputSpacing(x[1] - x[0], y[1] - y[0], 1)
        stencil.SetOutputWholeExtent(0, len(x) - 1, 0, len(y) - 1, 0, 0)
        image = vtkImageStencilToImage()
        image.SetInputConnection(stencil.GetOutputPort())
        image.SetInsideValue(1)
        image.SetOutsideValue(0)
        image.SetOutputScalarTypeToUnsignedChar()
        image.Update()
        solid |= (
            vtk_to_numpy(image.GetOutput().GetPointData().GetScalars())
            .reshape(solid.shape)
            .astype(bool)
        )
    # Hardware present in the simulation at this height (geometry.py).
    for cx, cy in (
        [(0, 0), (42.5, 0), (-42.5, 0), (0, 42.5), (0, -42.5)]
        if 2.55 <= z <= 18
        else []
    ):
        solid |= np.hypot(x[None, :] - cx, y[:, None] - cy) < 3
    return solid


def horizontal(designs, destination, height=9.6):
    fig, axes = plt.subplots(
        1,
        len(designs),
        figsize=(4.7 * len(designs), 4.6),
        layout="constrained",
        sharey=True,
    )
    xx = np.arange(-95, 95.01, 0.2)
    yy = np.arange(-100, 25.01, 0.2)
    for ax, (title, folder) in zip(axes, designs):
        g, (x, y, z), mask, f = load(folder, "wind100")
        k = np.argmin(abs(z - height))
        fluid = mask[k] != 1
        u, v = f[k, :, :, 0], f[k, :, :, 1]
        coords = np.array(
            np.meshgrid((yy - y[0]) / g["dx"], (xx - x[0]) / g["dx"], indexing="ij")
        )
        weight = map_coordinates(fluid.astype(float), coords, order=1)
        # Interpolate resolved fluid velocities for display. Grey indicates no sample.
        uv = [
            map_coordinates(a * fluid, coords, order=1) / np.maximum(weight, 1e-8)
            for a in (u, v)
        ]
        speed = np.ma.masked_where(weight <= 1e-8, np.hypot(*uv))
        im = ax.pcolormesh(
            xx,
            yy,
            speed,
            vmin=0,
            vmax=36,
            cmap="viridis",
            shading="nearest",
            rasterized=True,
        )
        ax.set_facecolor("#bdc5ca")
        ax.streamplot(
            x,
            y,
            np.ma.array(u, mask=~fluid),
            np.ma.array(v, mask=~fluid),
            density=2.4,
            color="white",
            linewidth=0.52,
            arrowsize=0.65,
        )
        solid = solid_section(folder, xx, yy, z[k])
        rgba = np.zeros((*solid.shape, 4))
        rgba[:, :, :3] = [0.18, 0.22, 0.25]
        rgba[:, :, 3] = solid
        ax.imshow(
            rgba,
            extent=[xx[0] - 0.1, xx[-1] + 0.1, yy[0] - 0.1, yy[-1] + 0.1],
            origin="lower",
            interpolation="nearest",
            zorder=4,
        )
        for theta in (-np.pi / 4, -3 * np.pi / 4) if height == 9.6 else ():
            ax.plot(
                np.array([66, 84]) * np.cos(theta),
                np.array([66, 84]) * np.sin(theta),
                color="orange",
                lw=2,
                zorder=5,
            )
        ax.set(
            xlim=(-95, 95),
            ylim=(-100, 25),
            aspect="equal",
            title=title,
            xlabel="Across roof (mm)",
        )
    axes[0].set_ylabel("Along roof (mm)")
    fig.colorbar(im, ax=axes, shrink=0.72, label="Mean horizontal speed (m/s)")
    fig.suptitle(
        f"Horizontal CAD section at {z[k]:.1f} mm  ·  100 km/h wind from below  ·  fan off",
        weight="bold",
    )
    fig.supxlabel(
        "Dark regions show the CAD and screw sections. Fluid velocities are interpolated from the 1.6 mm grid.",
        fontsize=10,
    )
    fig.savefig(destination, dpi=160)
    plt.close(fig)
