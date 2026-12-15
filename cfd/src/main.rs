use std::{env, fs, path::Path, time::Instant};
use wgpu::util::DeviceExt;
fn main() {
    pollster::block_on(run());
}
async fn run() {
    let a: Vec<String> = env::args().collect();
    let surface = a.get(12).is_some_and(|s| s == "--surface");
    assert!(
        a.len() == 12 || (a.len() == 13 && surface),
        "vent-flow DIR NX NY NZ DX_MM Z0_MM WIND_M_S DRIVE_PA STEPS OUTPUT SAMPLE_START [--surface]"
    );
    let dir = Path::new(&a[1]);
    let nx: u32 = a[2].parse().unwrap();
    let ny: u32 = a[3].parse().unwrap();
    let nz: u32 = a[4].parse().unwrap();
    let n = nx * ny * nz;
    let dx: f32 = a[5].parse().unwrap();
    let z0: f32 = a[6].parse().unwrap();
    let wind: f32 = a[7].parse().unwrap();
    let drive: f32 = a[8].parse().unwrap();
    let steps: u32 = a[9].parse().unwrap();
    let start: u32 = a[11].parse().unwrap();
    assert!(start < steps);
    let scale = wind.abs().max(8.0) / 0.08;
    let tau = 0.5 + 3. * 1.5e-5 / (dx * 0.001 * scale);
    let instance = wgpu::Instance::new(&wgpu::InstanceDescriptor {
        backends: wgpu::Backends::VULKAN,
        ..Default::default()
    });
    let adapter = instance
        .request_adapter(&wgpu::RequestAdapterOptions {
            power_preference: wgpu::PowerPreference::HighPerformance,
            ..Default::default()
        })
        .await
        .unwrap();
    println!(
        "{}; grid {nx}x{ny}x{nz}, velocity scale {scale}, tau {tau}",
        adapter.get_info().name
    );
    let (device, queue) = adapter
        .request_device(
            &wgpu::DeviceDescriptor {
                required_limits: adapter.limits(),
                ..Default::default()
            },
            None,
        )
        .await
        .unwrap();
    let mask: Vec<u32> = fs::read(dir.join("mask.bin"))
        .unwrap()
        .into_iter()
        .map(u32::from)
        .collect();
    assert_eq!(mask.len(), n as usize);
    let mb = device.create_buffer_init(&wgpu::util::BufferInitDescriptor {
        label: None,
        contents: bytemuck::cast_slice(&mask),
        usage: wgpu::BufferUsages::STORAGE,
    });
    let link_bytes = if surface {
        let bytes = fs::read(dir.join("wall-links.bin")).expect("missing CAD wall-link file");
        assert_eq!(bytes.len(), 20 * n as usize, "wall-link grid size mismatch");
        bytes
    } else {
        vec![0; 4]
    };
    let links = device.create_buffer_init(&wgpu::util::BufferInitDescriptor {
        label: Some("CAD wall crossings"),
        contents: &link_bytes,
        usage: wgpu::BufferUsages::STORAGE,
    });
    let buf = |size, usage| {
        device.create_buffer(&wgpu::BufferDescriptor {
            label: None,
            size,
            usage,
            mapped_at_creation: false,
        })
    };
    let pops = [
        buf(n as u64 * 76, wgpu::BufferUsages::STORAGE),
        buf(n as u64 * 76, wgpu::BufferUsages::STORAGE),
    ];
    let size = n as u64 * 16;
    let stats = buf(
        size,
        wgpu::BufferUsages::STORAGE | wgpu::BufferUsages::COPY_SRC,
    );
    let read = buf(
        size,
        wgpu::BufferUsages::MAP_READ | wgpu::BufferUsages::COPY_DST,
    );
    let shader = device.create_shader_module(wgpu::ShaderModuleDescriptor {
        label: None,
        source: wgpu::ShaderSource::Wgsl(include_str!("lbm.wgsl").into()),
    });
    let pipe = device.create_compute_pipeline(&wgpu::ComputePipelineDescriptor {
        label: None,
        layout: None,
        module: &shader,
        entry_point: Some("step"),
        compilation_options: Default::default(),
        cache: None,
    });
    let mut groups = Vec::new();
    for phase in 0..3 {
        let params = [
            nx,
            ny,
            nz,
            n,
            (wind / scale).to_bits(),
            (drive / (1.2 * scale * scale)).to_bits(),
            tau.to_bits(),
            z0.to_bits(),
            dx.to_bits(),
            u32::from(phase == 2),
            u32::from(phase == 0),
            u32::from(surface),
        ];
        let uniform = device.create_buffer_init(&wgpu::util::BufferInitDescriptor {
            label: None,
            contents: bytemuck::cast_slice(&params),
            usage: wgpu::BufferUsages::UNIFORM,
        });
        for side in 0..2 {
            let bindings = [&uniform, &mb, &pops[side], &pops[1 - side], &stats, &links];
            let entries: Vec<_> = bindings
                .iter()
                .enumerate()
                .map(|(i, b)| wgpu::BindGroupEntry {
                    binding: i as u32,
                    resource: b.as_entire_binding(),
                })
                .collect();
            groups.push(device.create_bind_group(&wgpu::BindGroupDescriptor {
                label: None,
                layout: &pipe.get_bind_group_layout(0),
                entries: &entries,
            }));
        }
    }
    let save = |path: &str, count: u32| {
        let mut enc = device.create_command_encoder(&Default::default());
        enc.copy_buffer_to_buffer(&stats, 0, &read, 0, size);
        queue.submit([enc.finish()]);
        let slice = read.slice(..);
        slice.map_async(wgpu::MapMode::Read, |r| r.unwrap());
        device.poll(wgpu::Maintain::Wait);
        let mapped = slice.get_mapped_range();
        let mut field: Vec<f32> = bytemuck::cast_slice(&mapped).to_vec();
        for cell in field.chunks_exact_mut(4) {
            for (k, v) in cell.iter_mut().enumerate() {
                *v *= if k == 3 {
                    1.2 * scale * scale / 3.
                } else {
                    scale
                };
                *v /= count as f32;
                assert!(v.is_finite(), "unstable flow field");
            }
        }
        fs::write(path, bytemuck::cast_slice(&field)).unwrap();
        drop(mapped);
        read.unmap();
    };
    let now = Instant::now();
    for batch in (0..=steps).step_by(32) {
        let mut enc = device.create_command_encoder(&Default::default());
        {
            let mut pass = enc.begin_compute_pass(&Default::default());
            pass.set_pipeline(&pipe);
            for k in batch..(batch + 32).min(steps + 1) {
                let phase = if k == 0 {
                    0
                } else if k > start {
                    2
                } else {
                    1
                };
                pass.set_bind_group(0, &groups[(2 * phase + k % 2) as usize], &[]);
                pass.dispatch_workgroups(n.div_ceil(128), 1, 1);
            }
        }
        queue.submit([enc.finish()]);
        device.poll(wgpu::Maintain::Wait);
        let last = (batch + 31).min(steps);
        if last == start + (steps - start) / 2 {
            save(&format!("{}.half", a[10]), last - start);
        }
        if batch % 512 == 0 {
            println!("step {batch} in {:.1}s", now.elapsed().as_secs_f32());
        }
    }
    save(&a[10], steps - start);
}
