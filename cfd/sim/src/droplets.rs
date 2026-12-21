//! One-way rain and roof-spray simulation against a saved airflow field.
use crate::{
    geometry::{self, Mesh, P, V},
    Case,
};
use anyhow::Result;
use rayon::prelude::*;
use std::{fs, path::Path};
use vent_run::Field;
fn drag(speed: f64, d: f64) -> f64 {
    let re = d * speed / 1.5e-5;
    let cd_re = if re < 1000. {
        24. * (1. + 0.15 * re.powf(0.687))
    } else {
        0.44 * re
    };
    0.75 * 1.2 / 1000. * 1.5e-5 / d.powi(2) * cd_re
}
fn fall_speed(d: f64) -> f64 {
    let (mut lo, mut hi) = (0., 20.);
    for _ in 0..48 {
        let mid = (lo + hi) / 2.;
        if mid * drag(mid, d) > 9.81 {
            hi = mid;
        } else {
            lo = mid;
        }
    }
    (lo + hi) / 2.
}
#[derive(Default)]
struct Track {
    hit: Option<P>,
    seam: bool,
    crest: bool,
    entered: bool,
    unsettled: bool,
    gallery: bool,
    over: bool,
}
fn trace(field: &Field, parts: &[Mesh], mut p: P, mut v: V, d: f64) -> Track {
    let mut result = Track::default();
    let (sin, cos) = field.grid.heading_deg.to_radians().sin_cos();
    const DT: f64 = 0.000025;
    for _ in 0..2400 {
        let slip = V::from(field.velocity(p.into())) - v;
        v += slip * (DT * drag(slip.norm(), d));
        v.z -= 9.81 * DT;
        let delta = v * (1000. * DT);
        let end = p + delta;
        let r = end.x.hypot(end.y);
        let across = (end.x * cos + end.y * sin).abs();
        if (r >= 50. && end.z <= 1.5) || ((77.5..=102.5).contains(&across) && end.z <= 7.) {
            return result;
        }
        if let Some(t) = geometry::first_hit(parts, p, delta) {
            let hit = p + delta * t;
            result.hit = Some(hit);
            result.crest =
                (65.0..=75.).contains(&hit.x.hypot(hit.y)) && (12.0..=15.88).contains(&hit.z);
            return result;
        }
        result.seam |= (73.5..75.5).contains(&r) && end.z > 1.5 && end.z < 4.2;
        result.gallery |= r < 74. && end.z < 24.;
        result.over |= r < 62. && end.z > 15.87 && end.z < 27.5;
        if r < 50. && end.z <= 0. {
            result.entered = true;
            return result;
        }
        if end.y >= 138. || end.z >= 95. || end.x.abs() >= 145. {
            return result;
        }
        p = end;
    }
    result.unsettled = true;
    result
}
pub fn run(
    dir: &Path,
    mode: &str,
    spray_origin_y: Option<f64>,
    spray_max_vz: Option<f64>,
) -> Result<()> {
    let prefix = spray_origin_y.map_or_else(|| mode.to_string(), |y| format!("spray-y{y}"));
    let prefix = match spray_max_vz {
        Some(speed) => format!("{prefix}-vz{speed}"),
        None => prefix,
    };
    let mut impacts = String::from("diameter_mm,launch_index,x_mm,y_mm,z_mm\n");
    let field = Field::open(dir, "field.bin")?;
    let case: Case = serde_json::from_slice(&fs::read(dir.join("case.json"))?)?;
    let parts = geometry::load_parts(&dir.join("meshes"), field.grid.heading_deg)?;
    let mut out=String::from("diameter_mm,launched,near_seam,upper_crest,through_roof,unsettled,near_gallery,over_inner_crest\n");
    for d in [0.00005, 0.0001, 0.0005, 0.0015] {
        let fall = fall_speed(d);
        let tracks: Vec<_> = (0..53 * 31)
            .into_par_iter()
            .map(|i| {
                let x = (i % 53) as f64 / 52.;
                let z = (i / 53) as f64 / 30.;
                let (p, v) = if mode == "spray" {
                    (
                        P::new(-100. + 200. * x, spray_origin_y.unwrap_or(-125.), 2.),
                        V::new(0., 15., 0.5 + (spray_max_vz.unwrap_or(7.) - 0.5) * z),
                    )
                } else {
                    (
                        P::new(-103. + 206. * x, -130., 2. + 60. * z),
                        V::new(0., f64::from(case.wind_m_s), -fall),
                    )
                };
                trace(&field, &parts, p, v, d)
            })
            .collect();
        let mut counts = [0; 6];
        for (index, t) in tracks.iter().enumerate() {
            if let Some(p) = t.hit {
                writeln!(
                    impacts,
                    "{},{index},{:.4},{:.4},{:.4}",
                    d * 1000.,
                    p.x,
                    p.y,
                    p.z
                )?;
            }
            for (sum, value) in
                counts
                    .iter_mut()
                    .zip([t.seam, t.crest, t.entered, t.unsettled, t.gallery, t.over])
            {
                *sum += u32::from(value);
            }
        }
        use std::fmt::Write;
        writeln!(
            out,
            "{},1643,{}",
            d * 1000.,
            counts.map(|v| v.to_string()).join(",")
        )?;
    }
    fs::write(dir.join(format!("{prefix}-impacts.csv")), impacts)?;
    fs::write(dir.join(format!("{prefix}.csv")), &out)?;
    print!("{out}");
    Ok(())
}
