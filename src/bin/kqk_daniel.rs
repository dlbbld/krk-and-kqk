//! kqk_daniel: access to the current methods.
#[path = "support/cli.rs"]
mod cli;
#[path = "support/measurement.rs"]
mod measurement;

fn main() {
    if let Err(error) = cli::run(measurement::Method::Queen) {
        eprintln!("{error}");
        std::process::exit(2);
    }
}
