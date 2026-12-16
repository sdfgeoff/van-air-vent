# Campervan roof vent

The editable assembly is [cad/Vent.FCStd](cad/Vent.FCStd). The roof opening is **Ø100 mm** with **eight M4 fasteners on a Ø125 mm pitch circle**. The rounded lid is Ø170.8 mm and the assembly rises 30 mm above the nominal roof. The prototype uses a 120 mm fan. Dimensions assume 1 mm roof sheet and 1.5 mm compressed bedding.

| Directory | Owns |
| --- | --- |
| [cad](cad/) | FreeCAD assembly, export tool, assembly order and bill of materials |
| [cfd/sim](cfd/sim/) | Installed mesh preparation, roof and fan boundary conditions, airflow solver, rain and roof-spray simulations |
| [cfd/analysis](cfd/analysis/) | Airflow integrals and offline interactive sections and streamlines |
| [cfd/run-format](cfd/run-format/) | Grid metadata and binary field reader shared by both Rust packages |
| [cases](cases/) | Reproducible solver settings |
| [studies](studies/) | Selected comparisons from the design experiments |

## Run the current design

From the repository root, with the FreeCAD Python modules, Rust, and a Vulkan compute adapter installed:

```sh
PYTHONPATH=/usr/lib/freecad/lib python cad/export.py build/assets
cargo build --manifest-path cfd/Cargo.toml --workspace --release --locked
cfd/target/release/vent-flow flow build/assets/installed cases/headwind.json build/headwind
cfd/target/release/vent-flow droplets build/headwind spray
cfd/target/release/vent-flow droplets build/headwind rain
cfd/target/release/vent-analysis summary build/headwind
cfd/target/release/vent-analysis viewer build/headwind build/headwind.html
```

Open the HTML locally to move the horizontal or vertical cut plane and inspect streamlines. Installed meshes use the roof coordinate system in millimetres. For printing, use the separate bed-oriented files in `build/assets/print/`. Adjust the FreeCAD sketch, re-export, and choose a new run directory to compare designs. No fan manufacturer model is needed for this workflow.

Older revision folders, drawings, fabrication aids, scripts and exports are available at tag **pre-layout-cleanup** (commit **2b58569**). Inspect a historical checkout separately with `git worktree add --detach ../vent-history pre-layout-cleanup`. The selected [curb study](studies/curb/) records the source and conditions of the most recent comparison.
