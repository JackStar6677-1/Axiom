use serde::{Deserialize, Serialize};
use std::f64::consts::PI;

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct GenesisConfig {
    pub nx: usize,
    pub dx: f64,
    pub dt: f64,
    pub c: f64,
    pub mass: f64,
    pub lambda: f64,
    pub n_steps: usize,
    pub packet_sigma: f64,
    pub packet_k0: f64,
    pub packet_amp: f64,
    pub periodic: bool,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct GenesisResult {
    pub cfl_number: f64,
    pub cfl_valid: bool,
    pub initial_energy: f64,
    pub final_energy: f64,
    pub max_relative_energy_drift: f64,
    pub light_cone_leakage: f64,
    pub max_group_speed_measured: f64,
    pub energy_history: Vec<f64>,
    pub probe_timeseries: Vec<f64>,
}

/// Symplectic 4th-order Yoshida composition for the 1D Klein-Gordon nonlinear Hamiltonian lattice:
/// H = sum_i [ 0.5 * pi_i^2 + 0.5 * c^2 * ((phi_{i+1} - phi_i)/dx)^2 + 0.5 * m^2 * phi_i^2 + 0.25 * lambda * phi_i^4 ] * dx
pub fn run_genesis(cfg: &GenesisConfig) -> GenesisResult {
    let n = cfg.nx.max(32);
    let dx = cfg.dx;
    let dt = cfg.dt;
    let c = cfg.c;
    let m2 = cfg.mass * cfg.mass;
    let lam = cfg.lambda;

    let cfl = c * dt / dx;
    let cfl_valid = cfl <= 0.5;

    let mut phi = vec![0.0_f64; n];
    let mut pi = vec![0.0_f64; n];

    let x0 = (n as f64 * 0.5) * dx;
    let sig = cfg.packet_sigma.max(dx);
    for i in 0..n {
        let x = i as f64 * dx;
        let dx_c = x - x0;
        let env = (-0.5 * (dx_c / sig).powi(2)).exp();
        let phase = cfg.packet_k0 * dx_c;
        phi[i] = cfg.packet_amp * env * phase.cos();
        // Right-moving initial wavepacket momentum: pi = -d_t phi ~ v_g * d_x phi
        let omega0 = (c * c * cfg.packet_k0 * cfg.packet_k0 + m2).sqrt().max(1e-9);
        let vg = c * c * cfg.packet_k0 / omega0;
        let dphi_dx = cfg.packet_amp
            * env
            * (-(dx_c / (sig * sig)) * phase.cos() - cfg.packet_k0 * phase.sin());
        pi[i] = -vg * dphi_dx;
    }

    let compute_energy = |p: &[f64], v: &[f64]| -> f64 {
        let mut e = 0.0_f64;
        for i in 0..n {
            let next = if cfg.periodic { (i + 1) % n } else { (i + 1).min(n - 1) };
            let grad = (p[next] - p[i]) / dx;
            let e_dens = 0.5 * v[i] * v[i]
                + 0.5 * c * c * grad * grad
                + 0.5 * m2 * p[i] * p[i]
                + 0.25 * lam * p[i].powi(4);
            e += e_dens * dx;
        }
        e
    };

    let compute_force = |p: &[f64], f_out: &mut [f64]| {
        let inv_dx2 = 1.0 / (dx * dx);
        for i in 0..n {
            let (left, right) = if cfg.periodic {
                ((i + n - 1) % n, (i + 1) % n)
            } else {
                (i.saturating_sub(1), (i + 1).min(n - 1))
            };
            let lap = (p[right] - 2.0 * p[i] + p[left]) * inv_dx2;
            f_out[i] = c * c * lap - m2 * p[i] - lam * p[i].powi(3);
        }
    };

    let initial_energy = compute_energy(&phi, &pi).max(1e-18);
    let mut max_rel_drift = 0.0_f64;
    let mut energy_history = Vec::with_capacity(cfg.n_steps / 10 + 2);
    let mut probe_timeseries = Vec::with_capacity(cfg.n_steps);
    energy_history.push(initial_energy);

    // 4th-order Yoshida symplectic coefficients
    let cbrt2 = 2.0_f64.cbrt();
    let w1 = 1.0 / (2.0 - cbrt2);
    let w0 = -cbrt2 * w1;
    let c_coeffs = [0.5 * w1, 0.5 * (w0 + w1), 0.5 * (w0 + w1), 0.5 * w1];
    let d_coeffs = [w1, w0, w1];

    let mut force = vec![0.0_f64; n];
    let probe_idx = (n * 3) / 4;

    for step in 0..cfg.n_steps {
        for s in 0..3 {
            let c_s = c_coeffs[s];
            let d_s = d_coeffs[s];
            for i in 0..n {
                phi[i] += c_s * dt * pi[i];
            }
            compute_force(&phi, &mut force);
            for i in 0..n {
                pi[i] += d_s * dt * force[i];
            }
        }
        let c_last = c_coeffs[3];
        for i in 0..n {
            phi[i] += c_last * dt * pi[i];
        }

        probe_timeseries.push(phi[probe_idx]);
        if (step + 1) % 10 == 0 || step + 1 == cfg.n_steps {
            let e = compute_energy(&phi, &pi);
            energy_history.push(e);
            let drift = (e - initial_energy).abs() / initial_energy;
            if drift > max_rel_drift {
                max_rel_drift = drift;
            }
        }
    }

    let final_energy = compute_energy(&phi, &pi);

    // Measure energy density outside the causal light cone |x - x0| > c * T + 4 * sigma
    let total_t = cfg.n_steps as f64 * dt;
    let causal_radius = c * total_t + 4.0 * sig;
    let mut outside_e = 0.0_f64;
    for i in 0..n {
        let x = i as f64 * dx;
        let dist = if cfg.periodic {
            let d = (x - x0).abs();
            d.min(n as f64 * dx - d)
        } else {
            (x - x0).abs()
        };
        if dist > causal_radius {
            let next = if cfg.periodic { (i + 1) % n } else { (i + 1).min(n - 1) };
            let grad = (phi[next] - phi[i]) / dx;
            let e_dens = 0.5 * pi[i] * pi[i] + 0.5 * c * c * grad * grad + 0.5 * m2 * phi[i] * phi[i];
            outside_e += e_dens * dx;
        }
    }
    let light_cone_leakage = outside_e / initial_energy;

    // Estimate peak energy centroid speed
    let mut num = 0.0_f64;
    let mut den = 0.0_f64;
    for i in 0..n {
        let x = i as f64 * dx;
        let e_loc = 0.5 * pi[i] * pi[i] + 0.5 * m2 * phi[i] * phi[i];
        num += (x - x0) * e_loc;
        den += e_loc;
    }
    let x_mean = if den > 1e-18 { num / den } else { 0.0 };
    let max_group_speed_measured = if total_t > 0.0 {
        (x_mean / total_t).abs()
    } else {
        0.0
    };

    let _ = PI;
    GenesisResult {
        cfl_number: cfl,
        cfl_valid,
        initial_energy,
        final_energy,
        max_relative_energy_drift: max_rel_drift,
        light_cone_leakage,
        max_group_speed_measured,
        energy_history,
        probe_timeseries,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_klein_gordon_symplectic_energy_and_light_cone() {
        let cfg = GenesisConfig {
            nx: 512,
            dx: 0.1,
            dt: 0.02,
            c: 1.0,
            mass: 0.5,
            lambda: 0.1,
            n_steps: 600, // T = 12.0, causal radius ~ 12 + 4 = 16, half-domain = 25.6
            packet_sigma: 1.0,
            packet_k0: 2.0,
            packet_amp: 0.5,
            periodic: true,
        };
        let res = run_genesis(&cfg);
        assert!(res.cfl_valid);
        assert!(res.max_relative_energy_drift < 1e-6, "drift={}", res.max_relative_energy_drift);
        assert!(res.light_cone_leakage < 1e-8, "leakage={}", res.light_cone_leakage);
        assert!(res.max_group_speed_measured <= cfg.c + 1e-6);
    }
}
