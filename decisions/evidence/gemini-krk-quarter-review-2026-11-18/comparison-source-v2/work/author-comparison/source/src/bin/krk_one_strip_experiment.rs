//! Separate experimental entry point; released method selectors are unchanged.
#[path = "support/measurement.rs"]
#[allow(dead_code)] // Shared measurement also contains the other release methods.
mod measurement;
use measurement::{Measurement, Method};
use std::io::{self, Read};

fn run() -> Result<(), String> {
    let mut args = std::env::args().skip(1);
    match args.next().as_deref().unwrap_or("help") {
        "build-id" => println!("{}", krk_and_kqk::build_id()),
        "audit" => Measurement::new(Method::HalfOneStrip).report(),
        "graph" => Measurement::new(Method::HalfOneStrip)
            .print_graph()
            .map_err(|error| error.to_string())?,
        "compare" => {
            let baseline = Measurement::new(Method::Half).root_values();
            let experiment = Measurement::new(Method::HalfOneStrip).root_values();
            println!("fen,baseline,mandatory_one_strip,delta");
            for ((fen, before), (after_fen, after)) in baseline.into_iter().zip(experiment) {
                assert_eq!(fen, after_fen);
                let number =
                    |n: Option<usize>| n.map_or_else(|| "failure".into(), |n| n.to_string());
                let delta = before.zip(after).map_or_else(
                    || "failure".into(),
                    |(a, b)| (b as i32 - a as i32).to_string(),
                );
                println!("{fen},{},{},{delta}", number(before), number(after));
            }
        }
        mode @ ("game" | "moves") => {
            let mut fens: Vec<String> = args.collect();
            if fens.is_empty() {
                let mut input = String::new();
                io::stdin()
                    .read_to_string(&mut input)
                    .map_err(|error| error.to_string())?;
                fens = input
                    .lines()
                    .filter(|line| !line.trim().is_empty())
                    .map(|s| s.trim().to_owned())
                    .collect();
            }
            if mode == "moves" {
                for fen in fens {
                    measurement::print_moves(Method::HalfOneStrip, &fen)?;
                }
            } else {
                let graph = Measurement::new(Method::HalfOneStrip);
                for fen in fens {
                    println!("{fen} | {}", graph.longest_line(&fen)?.join(" "));
                }
            }
        }
        "help" => println!("krk_one_strip_experiment audit|compare|graph|game|moves|build-id"),
        mode => return Err(format!("unknown experiment command {mode:?}")),
    }
    Ok(())
}

fn main() {
    if let Err(error) = run() {
        eprintln!("{error}");
        std::process::exit(2);
    }
}
