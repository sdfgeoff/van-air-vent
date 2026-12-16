//! File format shared by the simulator and analysis programs. Lengths are mm.
use anyhow::{ensure, Result};
use serde::{Deserialize, Serialize};
use std::{fs, path::Path};

#[derive(Serialize, Deserialize, Clone)]
pub struct Grid {
    pub nx: usize,
    pub ny: usize,
    pub nz: usize,
    pub dx: f64,
    pub origin: [f64; 3],
    pub heading_deg: f64,
}
impl Grid {
    pub fn len(&self) -> usize {
        self.nx * self.ny * self.nz
    }
    pub fn is_empty(&self) -> bool {
        self.len() == 0
    }
    pub fn index(&self, x: usize, y: usize, z: usize) -> usize {
        (z * self.ny + y) * self.nx + x
    }
    pub fn point(&self, i: usize) -> [f64; 3] {
        let xyz = [i % self.nx, i / self.nx % self.ny, i / self.nx / self.ny];
        std::array::from_fn(|k| self.origin[k] + self.dx * xyz[k] as f64)
    }
}
pub struct Field {
    pub grid: Grid,
    pub data: Vec<[f32; 4]>,
    pub mask: Vec<u8>,
}
impl Field {
    pub fn open(dir: &Path, name: &str) -> Result<Self> {
        let grid: Grid = serde_json::from_slice(&fs::read(dir.join("grid.json"))?)?;
        ensure!(
            grid.dx.is_finite() && grid.dx > 0. && grid.nx >= 2 && grid.ny >= 2 && grid.nz >= 2,
            "invalid grid"
        );
        let bytes = fs::read(dir.join(name))?;
        let mask = fs::read(dir.join("mask.bin"))?;
        ensure!(
            bytes.len() == grid.len() * 16 && mask.len() == grid.len(),
            "field/grid size mismatch"
        );
        let data = bytes
            .chunks_exact(16)
            .map(|v| {
                std::array::from_fn(|k| f32::from_le_bytes(v[k * 4..k * 4 + 4].try_into().unwrap()))
            })
            .collect();
        Ok(Self { grid, data, mask })
    }
    pub fn velocity(&self, p: [f64; 3]) -> [f64; 3] {
        let g = &self.grid;
        let dims = [g.nx, g.ny, g.nz];
        let pos: [f64; 3] =
            std::array::from_fn(|k| ((p[k] - g.origin[k]) / g.dx).clamp(0., (dims[k] - 1) as f64));
        let lo = pos.map(|v| v.floor() as usize);
        let mut u = [0.; 3];
        for corner in 0..8 {
            let mut w = 1.;
            let mut at = lo;
            for k in 0..3 {
                let frac = pos[k] - lo[k] as f64;
                if corner & (1 << k) == 0 {
                    w *= 1. - frac;
                } else {
                    w *= frac;
                    at[k] = (at[k] + 1).min(dims[k] - 1);
                }
            }
            let v = self.data[g.index(at[0], at[1], at[2])];
            for k in 0..3 {
                u[k] += w * f64::from(v[k]);
            }
        }
        u
    }
}
