//! KQK executable entry point.
#[path = "kqk_daniel/cli.rs"]
mod cli;
#[path = "kqk_daniel/commands.rs"]
mod commands;
#[path = "kqk_daniel/measurements.rs"]
mod measurements;
#[cfg(test)]
#[path = "kqk_daniel/tests.rs"]
mod tests;
#[path = "kqk_daniel/variants.rs"]
mod variants;

fn main() {
    cli::run();
}

/// FNV-1a over the fixed KQK source list with canonical LF line endings.
pub fn build_id() -> String {
    const SOURCES: [&str; 9] = [
        include_str!("../board.rs"),
        include_str!("../kqk.rs"),
        include_str!("../kqk/position.rs"),
        include_str!("../kqk/instrumentation.rs"),
        include_str!("kqk_daniel/variants.rs"),
        include_str!("kqk_daniel/measurements.rs"),
        include_str!("kqk_daniel/commands.rs"),
        include_str!("kqk_daniel/cli.rs"),
        include_str!("kqk_daniel.rs"),
    ];
    let mut h: u64 = 0xcbf2_9ce4_8422_2325;
    for src in SOURCES {
        let bytes = src.as_bytes();
        for (i, b) in bytes.iter().enumerate() {
            if *b == b'\r' && bytes.get(i + 1) == Some(&b'\n') {
                continue;
            }
            h ^= *b as u64;
            h = h.wrapping_mul(0x100_0000_01b3);
        }
    }
    format!("{h:016x}")
}
