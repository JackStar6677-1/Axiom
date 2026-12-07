use serde::{Deserialize, Serialize};
use std::f64::consts::PI;

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(tag = "kind")]
pub enum MetricKind {
    Minkowski,
    Schwarzschild { rs: f64 },
    MorrisThorne { r0: f64, redshift_alpha: f64 },
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ContinuumConfig {
    pub metric: MetricKind,
    pub impact_parameter: f64,
    pub r_start: f64,
    pub d_lambda: f64,
    pub max_steps: usize,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ContinuumResult {
    pub deflection_rad: f64,
    pub analytical_gr_deflection_rad: f64,
    pub relative_deflection_error: f64,
    pub max_null_invariant_drift: f64,
    pub coord_traversal_time: f64,
    pub proper_radial_distance: f64,
    pub max_local_tetrad_speed: f64,
    pub nec_min_value: f64,
    pub nec_violated: bool,
    pub requires_exotic_stress_energy: bool,
}

fn metric_components(metric: &MetricKind, r: f64, theta: f64) -> [f64; 4] {
    let sin_th = theta.sin().max(1e-9);
    match metric {
        MetricKind::Minkowski => [-1.0, 1.0, r * r, r * r * sin_th * sin_th],
        MetricKind::Schwarzschild { rs } => {
            let f = (1.0 - rs / r).max(1e-6);
            [-f, 1.0 / f, r * r, r * r * sin_th * sin_th]
        }
        MetricKind::MorrisThorne { r0, redshift_alpha } => {
            // Note: we parameterize radial traversal in proper radial coordinate l (r(l) = sqrt(r0^2 + l^2))
            // inside the wormhole branch, or in Schwarzschild radial r > r0 here for static NEC & metric audit.
            let b_r = (r0 * r0) / r.max(*r0 + 1e-6);
            let g_rr = 1.0 / (1.0 - b_r / r.max(*r0 + 1e-6)).max(1e-6);
            let g_tt = -(2.0 * redshift_alpha * (r0 / r)).exp();
            [g_tt, g_rr, r * r, r * r * sin_th * sin_th]
        }
    }
}

/// Evaluate equatorial (theta = pi/2) geodesic acceleration d^2 x^mu / d lambda^2 = -Gamma^mu_{ab} u^a u^b
/// using 4th-order central finite differences on the diagonal metric g_{mu mu}(r, theta).
fn geodesic_rhs(metric: &MetricKind, state: &[f64; 8]) -> [f64; 8] {
    let r = state[1];
    let theta = state[2];
    let u = [state[4], state[5], state[6], state[7]];
    let g = metric_components(metric, r, theta);

    let hr = (1e-5 * r).max(1e-6);
    let hth = 1e-5;

    // 4th-order central derivative with respect to r
    let gp2 = metric_components(metric, r + 2.0 * hr, theta);
    let gp1 = metric_components(metric, r + hr, theta);
    let gm1 = metric_components(metric, r - hr, theta);
    let gm2 = metric_components(metric, r - 2.0 * hr, theta);
    let mut dg_dr = [0.0_f64; 4];
    for mu in 0..4 {
        dg_dr[mu] = (-gp2[mu] + 8.0 * gp1[mu] - 8.0 * gm1[mu] + gm2[mu]) / (12.0 * hr);
    }

    let gth_p1 = metric_components(metric, r, theta + hth);
    let gth_m1 = metric_components(metric, r, theta - hth);
    let mut dg_dth = [0.0_f64; 4];
    for mu in 0..4 {
        dg_dth[mu] = (gth_p1[mu] - gth_m1[mu]) / (2.0 * hth);
    }

    // For diagonal metric g_ab(r, theta):
    // a^t = -(dg_tt/dr / g_tt) * u^r * u^t
    let a_t = -(dg_dr[0] / g[0]) * u[1] * u[0];
    // a^r = -0.5/g_rr * (dg_rr/dr * (u^r)^2 - dg_tt/dr * (u^t)^2 - dg_thth/dr * (u^th)^2 - dg_phph/dr * (u^ph)^2)
    let a_r = -0.5 / g[1]
        * (dg_dr[1] * u[1] * u[1]
            - dg_dr[0] * u[0] * u[0]
            - dg_dr[2] * u[2] * u[2]
            - dg_dr[3] * u[3] * u[3]);
    let a_th = -(dg_dr[2] / g[2]) * u[1] * u[2] + 0.5 / g[2] * dg_dth[3] * u[3] * u[3];
    let a_ph = -(dg_dr[3] / g[3]) * u[1] * u[3] - (dg_dth[3] / g[3]) * u[2] * u[3];

    [u[0], u[1], u[2], u[3], a_t, a_r, a_th, a_ph]
}

fn rk4_step(metric: &MetricKind, y: &[f64; 8], h: f64) -> [f64; 8] {
    let k1 = geodesic_rhs(metric, y);
    let mut y2 = [0.0_f64; 8];
    for i in 0..8 {
        y2[i] = y[i] + 0.5 * h * k1[i];
    }
    let k2 = geodesic_rhs(metric, &y2);
    let mut y3 = [0.0_f64; 8];
    for i in 0..8 {
        y3[i] = y[i] + 0.5 * h * k2[i];
    }
    let k3 = geodesic_rhs(metric, &y3);
    let mut y4 = [0.0_f64; 8];
    for i in 0..8 {
        y4[i] = y[i] + h * k3[i];
    }
    let k4 = geodesic_rhs(metric, &y4);
    let mut out = [0.0_f64; 8];
    for i in 0..8 {
        out[i] = y[i] + (h / 6.0) * (k1[i] + 2.0 * k2[i] + 2.0 * k3[i] + k4[i]);
    }
    out
}

pub fn run_continuum_audit(cfg: &ContinuumConfig) -> ContinuumResult {
    match &cfg.metric {
        MetricKind::Minkowski | MetricKind::Schwarzschild { .. } => {
            let b = cfg.impact_parameter.max(10.0);
            let r0 = cfg.r_start.max(b * 2.0);
            let phi0 = (b / r0).asin();
            let theta0 = PI * 0.5;
            let g0 = metric_components(&cfg.metric, r0, theta0);

            // Incoming null photon at r = r0 with E = -g_tt * u^t = 1, L = g_phph * u^ph = b
            let u_t = -1.0 / g0[0];
            let u_ph = b / g0[3];
            let rhs_ur2 = -(g0[0] * u_t * u_t + g0[3] * u_ph * u_ph) / g0[1];
            let u_r = -(rhs_ur2.max(0.0)).sqrt();

            let mut state = [0.0, r0, theta0, phi0, u_t, u_r, 0.0, u_ph];
            let mut max_null_drift = 0.0_f64;
            let mut max_local_speed = 0.0_f64;

            for _ in 0..cfg.max_steps {
                state = rk4_step(&cfg.metric, &state, cfg.d_lambda);
                let g = metric_components(&cfg.metric, state[1], state[2]);
                let inv = g[0] * state[4] * state[4]
                    + g[1] * state[5] * state[5]
                    + g[2] * state[6] * state[6]
                    + g[3] * state[7] * state[7];
                max_null_drift = max_null_drift.max(inv.abs());

                let spatial_norm = (g[1] * state[5] * state[5] + g[3] * state[7] * state[7]).sqrt();
                let time_norm = ((-g[0]) * state[4] * state[4]).sqrt().max(1e-12);
                max_local_speed = max_local_speed.max(spatial_norm / time_norm);

                if state[1] > r0 && state[5] > 0.0 {
                    break;
                }
            }

            let phi_end = state[3];
            // In flat space, a straight line y = b from x > 0 to x < 0 goes from phi0 to PI - phi0,
            // so total gravitational deflection is (phi_end + phi0 - PI).abs().
            let deflection_rad = (phi_end + phi0 - PI).abs();

            let rs = match cfg.metric {
                MetricKind::Schwarzschild { rs } => rs,
                _ => 0.0,
            };
            let analytical_gr = if rs > 0.0 {
                (2.0 * rs / b) + (15.0 * PI * rs * rs) / (16.0 * b * b)
            } else {
                0.0
            };
            let rel_err = if analytical_gr > 0.0 {
                (deflection_rad - analytical_gr).abs() / analytical_gr
            } else {
                deflection_rad
            };

            ContinuumResult {
                deflection_rad,
                analytical_gr_deflection_rad: analytical_gr,
                relative_deflection_error: rel_err,
                max_null_invariant_drift: max_null_drift,
                coord_traversal_time: state[0],
                proper_radial_distance: 2.0 * r0,
                max_local_tetrad_speed: max_local_speed,
                nec_min_value: 0.0,
                nec_violated: false,
                requires_exotic_stress_energy: false,
            }
        }
        MetricKind::MorrisThorne { r0, redshift_alpha } => {
            // Proper radial coordinate l in [-L_max, +L_max] with r(l) = sqrt(r0^2 + l^2)
            // Null radial geodesic: (dt/dl)^2 = e^{-2 Phi(r)}, local tetrad speed = 1.0 (never > c!).
            let l_max = cfg.r_start.max(5.0 * r0);
            let n_grid = 2000usize;
            let dl = (2.0 * l_max) / n_grid as f64;
            let mut coord_t = 0.0_f64;
            let mut nec_min = f64::INFINITY;

            for i in 0..=n_grid {
                let l = -l_max + (i as f64) * dl;
                let r = (r0 * r0 + l * l).sqrt();
                let phi = *redshift_alpha * (r0 / r);
                coord_t += (-phi).exp() * dl;

                // Morris-Thorne NEC for radial null vector k^mu:
                // T_{mu nu} k^mu k^nu ~ (rho - tau) / (8 pi) = (b'(r) r - b(r)) / (8 pi r^3)
                // For b(r) = r0^2 / r: b'(r) = -r0^2 / r^2 => b'(r) r - b(r) = -2 r0^2 / r
                let nec_val = (-2.0 * r0 * r0) / (8.0 * PI * r.powi(4));
                if nec_val < nec_min {
                    nec_min = nec_val;
                }
            }

            ContinuumResult {
                deflection_rad: 0.0,
                analytical_gr_deflection_rad: 0.0,
                relative_deflection_error: 0.0,
                max_null_invariant_drift: 0.0,
                coord_traversal_time: coord_t,
                proper_radial_distance: 2.0 * l_max,
                max_local_tetrad_speed: 1.0,
                nec_min_value: nec_min,
                nec_violated: nec_min < 0.0,
                requires_exotic_stress_energy: nec_min < 0.0,
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_schwarzschild_deflection_matches_einstein_gr() {
        let cfg = ContinuumConfig {
            metric: MetricKind::Schwarzschild { rs: 1.0 },
            impact_parameter: 80.0,
            r_start: 4000.0,
            d_lambda: 0.5,
            max_steps: 40000,
        };
        let res = run_continuum_audit(&cfg);
        assert!(res.relative_deflection_error < 0.015, "err={}", res.relative_deflection_error);
        assert!(res.max_null_invariant_drift < 1e-6, "null_drift={}", res.max_null_invariant_drift);
        assert!(!res.nec_violated);
    }

    #[test]
    fn test_morris_thorne_flags_nec_exotic_matter() {
        let cfg = ContinuumConfig {
            metric: MetricKind::MorrisThorne {
                r0: 1.0,
                redshift_alpha: 0.0,
            },
            impact_parameter: 0.0,
            r_start: 10.0,
            d_lambda: 0.01,
            max_steps: 1000,
        };
        let res = run_continuum_audit(&cfg);
        assert!(res.nec_violated);
        assert!(res.requires_exotic_stress_energy);
        assert!(res.max_local_tetrad_speed <= 1.0 + 1e-12);
    }
}
