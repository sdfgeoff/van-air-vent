//! Triangulated installed geometry. Rays use millimetres in the case frame.
use anyhow::{ensure, Result};
use parry3d_f64::{
    bounding_volume::Aabb,
    na::{Point3, Vector3},
    query::{PointQuery, Ray, RayCast},
    shape::TriMesh,
};
use rayon::prelude::*;
use serde::Deserialize;
use std::{fs, io::BufReader, path::Path};
use vent_run::Grid;
pub type P = Point3<f64>;
pub type V = Vector3<f64>;
#[derive(Deserialize)]
pub struct Manifest {
    pub units: String,
    pub parts: Vec<String>,
}
pub struct Mesh {
    solid: TriMesh,
    bounds: Aabb,
}
impl Mesh {
    pub fn load(path: &Path, angle: f64) -> Result<Self> {
        let raw = stl_io::read_stl(&mut BufReader::new(fs::File::open(path)?))?;
        ensure!(!raw.faces.is_empty(), "empty mesh {}", path.display());
        let (s, c) = angle.to_radians().sin_cos();
        let verts = raw
            .vertices
            .iter()
            .map(|v| {
                let (x, y) = (f64::from(v[0]), f64::from(v[1]));
                P::new(c * x - s * y, s * x + c * y, f64::from(v[2]))
            })
            .collect();
        let faces = raw
            .faces
            .iter()
            .map(|f| f.vertices.map(|i| i as u32))
            .collect();
        let solid = TriMesh::new(verts, faces);
        let bounds = *solid.local_aabb();
        Ok(Self { solid, bounds })
    }
    fn nearby(&self, p: P, margin: f64) -> bool {
        (0..3).all(|k| p[k] >= self.bounds.mins[k] - margin && p[k] <= self.bounds.maxs[k] + margin)
    }
    fn ray(&self, p: P, v: V, max: f64) -> Option<f64> {
        self.solid.cast_local_ray(&Ray::new(p, v), max, false)
    }
    // Intersections of a scanline with one closed component. The tiny
    // transverse offset avoids rays lying on a triangle edge or planar face.
    fn fill_row(&self, row: &mut [u8], g: &Grid, y: f64, z: f64) {
        if y < self.bounds.mins.y
            || y > self.bounds.maxs.y
            || z < self.bounds.mins.z
            || z > self.bounds.maxs.z
        {
            return;
        }
        let mut start = self.bounds.mins.x - 1.;
        let mut enter = None;
        while let Some(t) = self.ray(
            P::new(start, y + 1.7e-7, z + 2.3e-7),
            V::x(),
            self.bounds.maxs.x + 1. - start,
        ) {
            let hit = start + t;
            if let Some(left) = enter.take() {
                let idx =
                    |mm: f64| ((mm - g.origin[0]) / g.dx).ceil().clamp(0., g.nx as f64) as usize;
                row[idx(left)..idx(hit)].fill(1);
            } else {
                enter = Some(hit);
            }
            start = hit + 1e-6;
        }
    }
}
pub fn load_parts(dir: &Path, angle: f64) -> Result<Vec<Mesh>> {
    let m: Manifest = serde_json::from_slice(&fs::read(dir.join("meshes.json"))?)?;
    ensure!(
        m.units == "mm" && !m.parts.is_empty(),
        "expected installed meshes in millimetres"
    );
    m.parts
        .iter()
        .map(|name| Mesh::load(&dir.join(name), angle))
        .collect()
}
pub fn first_hit(parts: &[Mesh], p: P, v: V) -> Option<f64> {
    let margin = v.abs().max();
    parts
        .iter()
        .filter(|m| m.nearby(p, margin))
        .filter_map(|m| m.ray(p, v, 1.))
        .min_by(f64::total_cmp)
}
const DIR: [[f64; 3]; 9] = [
    [1., 0., 0.],
    [0., 1., 0.],
    [0., 0., 1.],
    [1., 1., 0.],
    [1., -1., 0.],
    [1., 0., 1.],
    [1., 0., -1.],
    [0., 1., 1.],
    [0., 1., -1.],
];
pub fn prepare(dir: &Path, g: &Grid, parts: &[Mesh]) -> Result<()> {
    let mut printed = vec![0u8; g.len()];
    printed
        .par_chunks_mut(g.nx)
        .enumerate()
        .for_each(|(row, cells)| {
            let [_, y, z] = g.point(row * g.nx);
            for part in parts {
                part.fill_row(cells, g, y, z);
            }
        });
    let (s, c) = g.heading_deg.to_radians().sin_cos();
    let mut bolts = Vec::new();
    for (radius, count, z0, z1) in [
        (62.5, 8, -11., 7.),
        (42.5, 4, 2.55, 18.),
        (0., 1, 2.55, 18.),
    ] {
        for i in 0..count {
            let a = g.heading_deg.to_radians() + std::f64::consts::TAU * i as f64 / count as f64;
            bolts.push((radius * a.cos(), radius * a.sin(), z0, z1));
        }
    }
    let mut mask = printed.clone();
    mask.par_iter_mut().enumerate().for_each(|(i, cell)| {
        if *cell == 1 {
            return;
        }
        let [x, y, z] = g.point(i);
        let r = x.hypot(y);
        let across = (x * c + y * s).abs();
        let along = (-x * s + y * c).abs();
        let roof = z >= -g.dx / 2. && z < 1.5 && r >= 50.;
        let ridge = (77.5..=102.5).contains(&across) && (0.0..7.).contains(&z);
        let frame =
            (-38.0..-10.5).contains(&z) && ((across.max(along) <= 60. && r >= 56.) || r < 21.);
        let fastener = bolts
            .iter()
            .any(|&(bx, by, lo, hi)| z >= lo && z <= hi && (x - bx).hypot(y - by) < 3.);
        if roof || ridge || frame || fastener {
            *cell = 1;
        } else if (21.0..56.).contains(&r) && (-26.0..-26. + g.dx).contains(&z) {
            *cell = 2;
        }
    });
    let mut links = vec![0u8; g.len() * 20];
    links.par_chunks_mut(20).enumerate().for_each(|(i, link)| {
        let (x, y, z) = (i % g.nx, i / g.nx % g.ny, i / g.nx / g.ny);
        if mask[i] == 1
            || x == 0
            || y == 0
            || z == 0
            || x + 1 == g.nx
            || y + 1 == g.ny
            || z + 1 == g.nz
        {
            return;
        }
        let p = P::from(g.point(i));
        if !parts.iter().any(|m| m.nearby(p, g.dx)) {
            return;
        }
        // A fluid centre exactly on a CAD face is a zero-length wall link,
        // including for tangent rays. Ray/triangle tests alone miss this case.
        let on_wall = parts.iter().any(|m| {
            m.nearby(p, 1e-9)
                && (m.solid.project_local_point(&p, false).point - p).norm_squared() <= 1e-18
        });
        for (pair, d) in DIR.iter().enumerate() {
            for reverse in 0..2 {
                let v = V::from(*d) * if reverse == 0 { -1. } else { 1. };
                let j = g.index(
                    (x as isize + v.x as isize) as usize,
                    (y as isize + v.y as isize) as usize,
                    (z as isize + v.z as isize) as usize,
                );
                if printed[j] == 0 && mask[j] == 1 {
                    continue;
                }
                if on_wall {
                    link[2 * pair + reverse] = 1;
                } else if let Some(t) = first_hit(parts, p, v * g.dx) {
                    link[2 * pair + reverse] = 1 + (252. * t.clamp(0., 1.)).round() as u8;
                }
            }
        }
    });
    fs::write(dir.join("wall-links.bin"), links)?;
    fs::write(dir.join("mask.bin"), mask)?;
    Ok(())
}
