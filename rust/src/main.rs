use axiom_core::continuum::{run_continuum_audit, ContinuumConfig};
use axiom_core::genesis::{run_genesis, GenesisConfig};
use axiom_core::nexus::{run_nexus, NexusConfig};
use axiom_core::spectrum::{compute_psd_and_metrics, dedrift_search, iq_modulate_demodulate};
use clap::{Parser, Subcommand};
use serde::Deserialize;
use std::fs::{self, File};
use std::io::Read;
use std::path::PathBuf;

#[derive(Parser)]
#[command(name = "axiom-cli", version, about = "PROJECT AXIOM High-Performance Rust Engine")]
struct Cli {
    #[command(subcommand)]
    command: Commands,
}

#[derive(Subcommand)]
enum Commands {
    Dedrift {
        #[arg(long)]
        input_bin: PathBuf,
        #[arg(long)]
        meta_json: PathBuf,
        #[arg(long)]
        out_json: PathBuf,
    },
    Psd {
        #[arg(long)]
        input_bin: PathBuf,
        #[arg(long)]
        sample_rate: f64,
        #[arg(long, default_value_t = 1024)]
        fft_size: usize,
        #[arg(long)]
        out_json: PathBuf,
    },
    IqCheck {
        #[arg(long, default_value_t = 512)]
        n_bits: usize,
        #[arg(long, default_value_t = 16)]
        sps: usize,
        #[arg(long, default_value_t = 1000.0)]
        carrier_hz: f64,
        #[arg(long, default_value_t = 16000.0)]
        sample_rate: f64,
        #[arg(long, default_value_t = 0.05)]
        noise_std: f64,
        #[arg(long)]
        out_json: PathBuf,
    },
    GenesisRun {
        #[arg(long)]
        config_json: PathBuf,
        #[arg(long)]
        out_json: PathBuf,
    },
    NexusRun {
        #[arg(long)]
        config_json: PathBuf,
        #[arg(long)]
        out_json: PathBuf,
    },
    ContinuumAudit {
        #[arg(long)]
        config_json: PathBuf,
        #[arg(long)]
        out_json: PathBuf,
    },
}

#[derive(Deserialize)]
struct DedriftMeta {
    n_time: usize,
    n_freq: usize,
    fch1_mhz: f64,
    foff_mhz: f64,
    tsamp_sec: f64,
    min_drift_hz_s: f64,
    max_drift_hz_s: f64,
    n_drift_steps: usize,
    top_k: usize,
    min_chan_sep: usize,
}

fn read_f32_bin(path: &PathBuf) -> Vec<f32> {
    let mut f = File::open(path).expect("failed to open binary f32 file");
    let mut buf = Vec::new();
    f.read_to_end(&mut buf).expect("failed to read binary f32 file");
    assert_eq!(buf.len() % 4, 0, "binary f32 length must be divisible by 4");
    buf.chunks_exact(4)
        .map(|c| f32::from_le_bytes([c[0], c[1], c[2], c[3]]))
        .collect()
}

fn read_f64_bin(path: &PathBuf) -> Vec<f64> {
    let mut f = File::open(path).expect("failed to open binary f64 file");
    let mut buf = Vec::new();
    f.read_to_end(&mut buf).expect("failed to read binary f64 file");
    assert_eq!(buf.len() % 8, 0, "binary f64 length must be divisible by 8");
    buf.chunks_exact(8)
        .map(|c| f64::from_le_bytes([c[0], c[1], c[2], c[3], c[4], c[5], c[6], c[7]]))
        .collect()
}

fn write_json<T: serde::Serialize>(path: &PathBuf, data: &T) {
    let json = serde_json::to_string_pretty(data).expect("failed to serialize JSON");
    fs::write(path, json).expect("failed to write output JSON");
}

fn main() {
    let cli = Cli::parse();
    match cli.command {
        Commands::Dedrift {
            input_bin,
            meta_json,
            out_json,
        } => {
            let meta_str = fs::read_to_string(&meta_json).expect("failed to read meta_json");
            let meta: DedriftMeta = serde_json::from_str(&meta_str).expect("invalid meta_json");
            let data = read_f32_bin(&input_bin);
            let out = dedrift_search(
                &data,
                meta.n_time,
                meta.n_freq,
                meta.fch1_mhz,
                meta.foff_mhz,
                meta.tsamp_sec,
                meta.min_drift_hz_s,
                meta.max_drift_hz_s,
                meta.n_drift_steps,
                meta.top_k,
                meta.min_chan_sep,
            );
            write_json(&out_json, &out);
        }
        Commands::Psd {
            input_bin,
            sample_rate,
            fft_size,
            out_json,
        } => {
            let sig = read_f64_bin(&input_bin);
            let out = compute_psd_and_metrics(&sig, sample_rate, fft_size);
            write_json(&out_json, &out);
        }
        Commands::IqCheck {
            n_bits,
            sps,
            carrier_hz,
            sample_rate,
            noise_std,
            out_json,
        } => {
            let out = iq_modulate_demodulate(n_bits, sps, carrier_hz, sample_rate, noise_std);
            write_json(&out_json, &out);
        }
        Commands::GenesisRun {
            config_json,
            out_json,
        } => {
            let s = fs::read_to_string(&config_json).expect("failed to read genesis config");
            let cfg: GenesisConfig = serde_json::from_str(&s).expect("invalid genesis config");
            let out = run_genesis(&cfg);
            write_json(&out_json, &out);
        }
        Commands::NexusRun {
            config_json,
            out_json,
        } => {
            let s = fs::read_to_string(&config_json).expect("failed to read nexus config");
            let cfg: NexusConfig = serde_json::from_str(&s).expect("invalid nexus config");
            let out = run_nexus(&cfg);
            write_json(&out_json, &out);
        }
        Commands::ContinuumAudit {
            config_json,
            out_json,
        } => {
            let s = fs::read_to_string(&config_json).expect("failed to read continuum config");
            let cfg: ContinuumConfig = serde_json::from_str(&s).expect("invalid continuum config");
            let out = run_continuum_audit(&cfg);
            write_json(&out_json, &out);
        }
    }
}
