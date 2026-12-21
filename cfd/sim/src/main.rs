mod droplets;
mod flow;
mod geometry;
use anyhow::{bail, ensure, Context, Result};
use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};
use std::{env, fs, path::Path};
use vent_run::Grid;
#[derive(Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
struct Case {
    spacing_mm: f64,
    heading_deg: f64,
    wind_m_s: f32,
    fan_pa: f32,
    steps: u32,
    sample_start: u32,
}
fn simulate(meshes: &Path, case_path: &Path, dir: &Path) -> Result<()> {
    let config = fs::read(case_path)?;
    let case: Case = serde_json::from_slice(&config)?;
    let dx = case.spacing_mm;
    ensure!(
        dx.is_finite() && dx > 0. && case.steps > case.sample_start && case.steps < u32::MAX,
        "invalid case parameters"
    );
    let dims = [320., 420., 160.].map(|l: f64| (l / dx).round_ties_even() as usize);
    ensure!(
        dims.iter().all(|&n| n >= 3)
            && dims
                .iter()
                .try_fold(1usize, |p, &v| p.checked_mul(v))
                .is_some_and(|n| n <= u32::MAX as usize / 76),
        "unsupported grid size"
    );
    let [nx, ny, nz] = dims;
    let grid = Grid {
        nx,
        ny,
        nz,
        dx,
        origin: [-(nx as f64 - 1.) * dx / 2., -175. + dx / 2., -52. + dx / 2.],
        heading_deg: case.heading_deg,
    };
    fs::create_dir(dir).with_context(|| {
        format!(
            "choose a new run directory with an existing parent: {}",
            dir.display()
        )
    })?;
    let snapshot = dir.join("meshes");
    fs::create_dir(&snapshot)?;
    let manifest = fs::read(meshes.join("meshes.json"))?;
    let inputs: geometry::Manifest = serde_json::from_slice(&manifest)?;
    fs::write(snapshot.join("meshes.json"), &manifest)?;
    let mut hashes = serde_json::Map::new();
    for name in inputs.parts {
        ensure!(
            Path::new(&name).components().count() == 1 && name.ends_with(".stl"),
            "invalid mesh name"
        );
        let data = fs::read(meshes.join(&name))?;
        hashes.insert(name.clone(), format!("{:x}", Sha256::digest(&data)).into());
        fs::write(snapshot.join(name), data)?;
    }
    fs::write(
        dir.join("geometry-sha256.json"),
        serde_json::to_vec_pretty(&hashes)?,
    )?;
    fs::write(dir.join("case.json"), config)?;
    fs::write(dir.join("grid.json"), serde_json::to_vec_pretty(&grid)?)?;
    let parts = geometry::load_parts(&snapshot, case.heading_deg)?;
    geometry::prepare(dir, &grid, &parts)?;
    pollster::block_on(flow::run(dir, &grid, &case));
    Ok(())
}
fn main() -> Result<()> {
    let args = env::args().skip(1).collect::<Vec<_>>();
    match &args[..]{
        [cmd,meshes,case,dir] if cmd=="flow"=>simulate(Path::new(meshes),Path::new(case),Path::new(dir)),
        [cmd, dir, mode, options @ ..] if cmd == "droplets" => {
            ensure!((mode == "rain" && options.is_empty()) || (mode == "spray" && options.len() <= 2),
                    "expected rain or spray [Y_MM [MAX_UPWARD_M_S]]");
            let value = |i: usize| -> Result<Option<f64>> {
                let n = options.get(i).map(|s| s.parse::<f64>()).transpose()?;
                ensure!(n.is_none_or(f64::is_finite), "expected a finite launch setting");
                Ok(n)
            };
            let speed = value(1)?;
            ensure!(speed.is_none_or(|v| v >= 0.5), "maximum launch speed must be at least 0.5 m/s");
            droplets::run(Path::new(dir), mode, value(0)?, speed)
        }
        _ => bail!("usage: vent-flow flow INSTALLED_MESHES CASE_JSON NEW_RUN_DIR | vent-flow droplets RUN_DIR rain|spray [Y_MM [MAX_UPWARD_M_S]]")
    }
}
