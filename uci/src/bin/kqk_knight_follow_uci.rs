#[path = "support/training_uci.rs"]
mod training_uci;

fn main() {
    training_uci::run(training_uci::Method::KnightFollow);
}
