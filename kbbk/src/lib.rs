//! Development method for king and two bishops against a lone king.

pub mod audit;
pub mod controller;
pub mod position;

/// FNV-1a, in the same order as tools/kbbk_validate.py. Exclude the article
/// programs, which neither compile nor call this crate.
pub fn build_id() -> String {
    let mut hash = 0xcbf2_9ce4_8422_2325_u64;
    for source in [
        include_str!("../Cargo.toml"),
        include_str!("lib.rs"),
        include_str!("position.rs"),
        include_str!("controller.rs"),
        include_str!("audit.rs"),
        include_str!("bin/kbbk_daniel.rs"),
    ] {
        for byte in source.replace("\r\n", "\n").bytes() {
            hash ^= u64::from(byte);
            hash = hash.wrapping_mul(0x100_0000_01b3);
        }
    }
    format!("{hash:016x}")
}
