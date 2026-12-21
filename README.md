# Campervan roof vent

The editable assembly is [cad/Vent.sc](cad/Vent.sc), a SolidCraft model. The roof opening is **Ø100 mm** with **eight M4 fasteners on a Ø125 mm pitch circle**. This experimental branch raises the curb crest and lid crown by 5 mm. The Ø172 mm lid rises 35 mm above the nominal roof with its drip edge at the original height. The prototype uses a 120 mm fan. Dimensions assume 1 mm roof sheet and 1.5 mm compressed bedding.

| Directory | Owns |
| --- | --- |
| [cad](cad/) | SolidCraft assembly, export tool, assembly order and bill of materials |
| [cfd/sim](cfd/sim/) | Installed mesh preparation, roof and fan boundary conditions, airflow solver, rain and roof-spray simulations |
| [cfd/analysis](cfd/analysis/) | Airflow integrals and offline interactive sections and streamlines |
| [cfd/run-format](cfd/run-format/) | Grid metadata and binary field reader shared by both Rust packages |
| [cases](cases/) | Reproducible solver settings |

## Run the current design

From the repository root, with SolidCraft's CLI (`solidcraft-cli`), Rust, and a Vulkan compute adapter installed:

```sh
python3 cad/export.py build/assets
cargo build --manifest-path cfd/Cargo.toml --workspace --release --locked
cfd/target/release/vent-flow flow build/assets/installed cases/headwind.json build/headwind
cfd/target/release/vent-flow droplets build/headwind spray
cfd/target/release/vent-flow droplets build/headwind rain
cfd/target/release/vent-analysis summary build/headwind
cfd/target/release/vent-analysis viewer build/headwind build/headwind.html
```

Open the HTML locally to orbit the scene, move the adjustable cut plane and inspect streamlines. The installed mesh (`installed/Vent.stl`, the whole assembly in one file) uses the roof coordinate system in millimetres. For printing, use the separate bed-oriented files in `build/assets/print/`. Adjust the SolidCraft model, re-export, and choose a new run directory to compare designs. No fan manufacturer model is needed for this workflow.

Older revision folders, drawings, fabrication aids, scripts and exports are available at tag **pre-layout-cleanup** (commit **2b58569**). Inspect a historical checkout separately with `git worktree add --detach ../vent-history pre-layout-cleanup`.

Experiment results are published in the Ventilation forum topic. Reply 2021 is the integral-curb comparison.
