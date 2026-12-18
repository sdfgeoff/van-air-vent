#!/usr/bin/env python3
"""Export the vent CAD for printing and CFD from the SolidCraft design.

SolidCraft (cad/Vent.sc) is the source of truth. In one headless
`solidcraft-cli` run the exporter

  1. marks each part's flat print face (``body.print_face``),
  2. writes bed-oriented STLs for printing into OUTPUT/print/, each laid on
     its print face at Z=0 with the centre of mass over the origin,
  3. writes the whole assembly as one mesh for the CFD solver,
     OUTPUT/installed/Vent.stl (plus Vent.step for CAD), as modelled,
  4. writes OUTPUT/installed/meshes.json, the solver's manifest.

The design file is never modified: the print-face marks exist only for the
duration of the run. To re-orient a printed part, update its point in
PRINT_FACES (it must lie well inside a flat face of the body), or mark print
faces in the SolidCraft app and drop the marking steps from build_script().

The fan reference geometry in the assembly (impeller, mount pads, label) is
not exported: the solver represents the fan as an analytic actuator.
"""

import argparse
import json
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SCRIPT_DIR.parent

DESIGN = SCRIPT_DIR / "Vent.sc"

# Bed-oriented print file (OUTPUT/print/<name>.stl) -> SolidCraft body name.
PRINT_PARTS = {
    "Curb": "Roof curb",
    "Lid": "Lid",
    "UpperRing": "Mesh retaining ring",
    "FairingTip": "Central fairing tip",
    "InternalMount": "Interior clamping plate",
    "ScreenGuard": "Cabin fan guard",
}

# A point in mm, in model coordinates, well inside each body's flat print
# face; the export lays the part on this face at Z=0. If a design edit moves
# the face out from under a point the CLI run fails: pick a new point, or
# mark the face in the app instead.
PRINT_FACES = {
    "Roof curb": [-0.9606, -50.5507, 0.0],
    "Mesh retaining ring": [-22.5156, -64.9815, 12.75],
    "Lid": [-0.012, 0.0002, 28.5],  # flat top; prints top-down
    "Central fairing tip": [-8.9435, -8.3596, 12.5],  # flat top, top-down
    "Interior clamping plate": [-61.8444, -20.7820, -11.0],
    "Cabin fan guard": [-51.6688, 39.3831, -42.0],
}

# The CFD solver takes the whole assembly as a single mesh, as modelled.
CFD_STL = "Vent.stl"
CFD_STEP = "Vent.step"
CFD_BODIES = list(PRINT_PARTS.values())


def build_script(print_dir: Path, installed_dir: Path) -> dict:
    commands = [
        {"command": "body.print_face", "params": {"body": body, "point": point}}
        for body, point in PRINT_FACES.items()
    ]
    for file_name, body in PRINT_PARTS.items():
        commands.append(
            {
                "command": "file.export",
                "params": {
                    "path": str(print_dir / f"{file_name}.stl"),
                    "bodies": [body],
                    "format": "stl",
                    "lay_on_print_faces": True,
                },
            }
        )
    commands.append(
        {
            "command": "file.export",
            "params": {
                "path": str(installed_dir / CFD_STL),
                "bodies": CFD_BODIES,
                "format": "stl",
            },
        }
    )
    commands.append(
        {
            "command": "file.export",
            "params": {
                "path": str(installed_dir / CFD_STEP),
                "bodies": CFD_BODIES,
                "format": "step",
            },
        }
    )
    return {"commands": commands}


def run_solidcraft(script: dict) -> dict:
    cli = shutil.which("solidcraft-cli")
    if cli is None:
        sys.exit("solidcraft-cli not found on PATH; install SolidCraft's CLI")
    if not DESIGN.is_file():
        sys.exit(f"design not found: {DESIGN}")
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as handle:
        json.dump(script, handle)
        script_path = Path(handle.name)
    try:
        proc = subprocess.run(
            [cli, "run", str(script_path), "--in", str(DESIGN)],
            capture_output=True,
            text=True,
        )
    finally:
        script_path.unlink(missing_ok=True)
    if proc.returncode != 0:
        sys.exit("solidcraft-cli run failed:\n" + (proc.stderr.strip() or proc.stdout.strip()))
    # `run` prints the design's measure report on stdout.
    try:
        return json.loads(proc.stdout)
    except json.JSONDecodeError:
        sys.exit("solidcraft-cli did not print a measure report; cannot verify bodies")


def stl_stats(path: Path) -> tuple[int, float, float]:
    """(triangle count, z-min, z-max) of a binary STL."""
    data = path.read_bytes()
    if len(data) < 84:
        raise ValueError(f"{path}: file too small to be an STL")
    count = int.from_bytes(data[80:84], "little")
    if len(data) != 84 + 50 * count:
        raise ValueError(f"{path}: header says {count} triangles but the file holds {(len(data) - 84) / 50:g}")
    if count == 0:
        return 0, float("inf"), float("-inf")
    z_min, z_max = float("inf"), float("-inf")
    for triangle in range(count):
        base = 84 + triangle * 50 + 12
        for vertex in range(3):
            z = struct.unpack_from("<f", data, base + vertex * 12 + 8)[0]
            if z < z_min:
                z_min = z
            if z > z_max:
                z_max = z
    return count, z_min, z_max


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "output",
        nargs="?",
        type=Path,
        default=PROJECT_DIR / "build" / "assets",
        help="asset directory to write (default: build/assets)",
    )
    args = parser.parse_args()
    installed_dir = args.output / "installed"
    print_dir = args.output / "print"
    installed_dir.mkdir(parents=True, exist_ok=True)
    print_dir.mkdir(parents=True, exist_ok=True)

    measure = run_solidcraft(build_script(print_dir, installed_dir))

    # The design must still be sound: every exported body a closed solid.
    bodies = {body["name"]: body for body in measure["bodies"]}
    for body in CFD_BODIES:
        info = bodies.get(body)
        if info is None:
            sys.exit(f"body disappeared from the design: {body}")
        if not info["closed"] or info["volume_mm3"] <= 0:
            sys.exit(f"body is not a closed solid: {body}")

    # Print copies must lie on the bed: their print face at Z=0.
    for file_name in PRINT_PARTS:
        count, z_min, z_max = stl_stats(print_dir / f"{file_name}.stl")
        if count == 0 or abs(z_min) > 0.01 or z_max <= z_min:
            sys.exit(
                f"{file_name}.stl: not laid on its print face "
                f"(tris={count}, z=[{z_min:g}, {z_max:g}])"
            )

    # The CFD mesh is the whole assembly: more than any single part. Its
    # triangle count equals the six bodies' untransformed tessellation; the
    # print meshes may differ by a few triangles apiece because laying a part
    # on its print face re-tessellates it (a warning here is expected, not an
    # error — a count near zero or far below the parts' sum is not).
    count, _, _ = stl_stats(installed_dir / CFD_STL)
    total = sum(stl_stats(print_dir / f"{name}.stl")[0] for name in PRINT_PARTS)
    if count == 0:
        sys.exit(f"{CFD_STL}: empty")
    if count != total:
        print(
            f"warning: {CFD_STL} has {count} triangles, the print parts have {total} between them",
            file=sys.stderr,
        )

    manifest = {"units": "mm", "parts": [CFD_STL]}
    (installed_dir / "meshes.json").write_text(json.dumps(manifest, indent=2) + "\n")

    # Remove stale generated artifacts no longer part of the export.
    keep = {
        installed_dir: {CFD_STL, CFD_STEP, "meshes.json"},
        print_dir: {f"{name}.stl" for name in PRINT_PARTS},
    }
    for directory, names in keep.items():
        for path in sorted(directory.iterdir()):
            if path.is_file() and path.suffix in {".stl", ".step"} and path.name not in names:
                path.unlink()
                print(f"removed stale {path.relative_to(args.output)}")

    for body in CFD_BODIES:
        info = bodies[body]
        bounds = info["bbox"]
        print(
            f"{body}: {info['volume_mm3']:.1f} mm^3, "
            f"z [{bounds['min'][2]:.2f}, {bounds['max'][2]:.2f}] mm"
        )
    print(f"wrote {installed_dir / CFD_STL} ({count} triangles, whole assembly)")
    print(f"wrote {installed_dir / CFD_STEP}")
    for file_name in PRINT_PARTS:
        print(f"wrote {print_dir / (file_name + '.stl')} (on its print face)")
    print(f"wrote {installed_dir / 'meshes.json'}")


if __name__ == "__main__":
    main()