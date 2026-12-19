use anyhow::{bail, Result};
use base64::{engine::general_purpose::STANDARD, Engine};
use flate2::{write::GzEncoder, Compression};
use serde_json::json;
use std::{env, fs, io::Write, path::Path};
use vent_run::Field;

fn report(f: &Field) -> Result<()> {
    let g = &f.grid;
    let z = (-g.origin[2] / g.dx).round().clamp(0., (g.nz - 1) as f64) as usize;
    let mut up = 0.;
    let mut down = 0.;
    for y in 0..g.ny {
        for x in 0..g.nx {
            let i = g.index(x, y, z);
            let [px, py, _] = g.point(i);
            if px.hypot(py) < 50. && f.mask[i] != 1 {
                let uz = f64::from(f.data[i][2]);
                up += uz.max(0.);
                down += (-uz).max(0.);
            }
        }
    }
    let scale = g.dx.powi(2) * 0.0036;
    println!(
        "{}",
        serde_json::to_string_pretty(
            &json!({"roof_plane_z_mm":g.point(g.index(0,0,z))[2],"inward_m3h":down*scale,"outward_m3h":up*scale,"net_outward_m3h":(up-down)*scale})
        )?
    );
    Ok(())
}
fn viewer(f: &Field, destination: &Path) -> Result<()> {
    let g = &f.grid;
    let mut scales = [0.001f32; 4];
    for (v, &mask) in f.data.iter().zip(&f.mask) {
        if mask != 1 {
            for k in 0..4 {
                scales[k] = scales[k].max(v[k].abs());
            }
        }
    }
    let mut zipped = GzEncoder::new(Vec::new(), Compression::fast());
    for z in 0..g.nz {
        for y in 0..g.ny {
            for x in 0..g.nx {
                let i = g.index(x, y, z);
                let packed: [u8; 4] = std::array::from_fn(|k| {
                    if f.mask[i] == 1 {
                        return 128;
                    }
                    let v = f.data[i][k];
                    ((126. * v.signum() * (v.abs() / scales[k]).sqrt()).round() as i8) as u8
                });
                zipped.write_all(&packed)?;
            }
        }
    }
    let fields = json!({"flow":{"shape":[g.nz,g.ny,g.nx],"origin":g.origin,
        "spacing":[g.dx,g.dx,g.dx],"scales":scales,"limit":scales[3],"name":"Mean airflow","data":STANDARD.encode(zipped.finish()?)}});
    let html = include_str!("../viewer.html")
        .replace(
            "/*THREE_BUNDLE*/ {}",
            include_str!("../vendor/three-bundle.js"),
        )
        .replace("/*FIELD_DATA*/ {}", &fields.to_string());
    fs::write(destination, html)?;
    Ok(())
}
fn main() -> Result<()> {
    let a = env::args().skip(1).collect::<Vec<_>>();
    match &a[..] {
        [cmd, dir] if cmd == "summary" => report(&Field::open(Path::new(dir), "field.bin")?),
        [cmd, dir, out] if cmd == "viewer" => {
            viewer(&Field::open(Path::new(dir), "field.bin")?, Path::new(out))
        }
        _ => {
            bail!("usage: vent-analysis summary RUN_DIR | vent-analysis viewer RUN_DIR OUTPUT.html")
        }
    }
}
