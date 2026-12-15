"""Run with Blender --background --python weather_export.py from cfd/."""

import math
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import bpy

source = Path("runs/guard-flare").resolve()
out = Path("results").resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
print_dir = source / "print"
print_dir.mkdir(exist_ok=True)
print_path = print_dir / "Guarded-Flare-Print.stl"
for name, rgb in [
    ("Curb", (0.16, 0.28, 0.30)),
    ("UpperRing", (0.52, 0.29, 0.16)),
    ("FairingTip", (0.34, 0.42, 0.43)),
    ("Lid", (0.15, 0.37, 0.43)),
]:
    bpy.ops.wm.stl_import(filepath=str(source / (name + ".stl")))
    obj = bpy.context.selected_objects[0]
    obj.name = name
    if name == "Lid":
        obj.rotation_euler[0] = math.pi
        obj.location.z = 30
        bpy.ops.wm.stl_export(filepath=str(print_path), export_selected_objects=True)
        obj.rotation_euler[0] = 0
        obj.location.z = 0
    if name == "Curb":
        obj.location.z = -1.5
        bpy.ops.wm.stl_export(
            filepath=str(print_dir / "Curb-Print.stl"), export_selected_objects=True
        )
        obj.location.z = 0
    # Merge coplanar STL facets in the preview only. The STEP and print exports
    # retain their original CAD tessellation and dimensions.
    modifier = obj.modifiers.new("Dissolve coplanar triangles", "DECIMATE")
    modifier.decimate_type = "DISSOLVE"
    modifier.angle_limit = math.radians(0.1)
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*rgb, 1)
    obj.data.materials.append(material)
    obj.scale = (0.001,) * 3
bpy.ops.export_scene.gltf(
    filepath=str(out / "Vent-weather-ring.glb"), export_format="GLB"
)
with ZipFile(out / "Vent-weather-ring-CAD.zip", "w", ZIP_DEFLATED) as bundle:
    for file in ("Guarded-Flare-Lid.step", "Smooth-Curb.step", print_path.name):
        bundle.write(print_path if file == print_path.name else source / file, file)
    bundle.write(print_dir / "Curb-Print.stl", "Curb-Print.stl")
    bundle.writestr(
        "Assembly.txt",
        """Wind-ring prototype for the revision W roof vent. Dimensions in mm.
Replace the lid and curb. Reuse the screen, upper ring, fairing tip, internal mount, guard and fasteners.
The unchanged roof interface is a 100 mm hole and eight M4 screws on a 125 mm pitch circle.
The outer ring is integral to the lid. Outside diameter 224 mm, roof-to-crown 30 mm.
The print STL for the lid is crown-down. The outer ring starts 5 mm above the bed. Generate removable supports
under the ring and its eight bridges. The curb STL places its flat flange on the bed. Check clearance under the actual solar panel.
This is a simulation prototype. Wind load, screen fouling, attachment fatigue and water sealing are untested.
""",
    )
