//! Independent KRK and KQK mating methods.
//!
//! [`board`] provides material-neutral board operations. [`core`] provides
//! KRK legality, move generation and exact distances. [`half`] and [`quarter`]
//! each use that core without depending on each other. [`kqk`] uses only the
//! board layer. Executable drivers and measurements live under `src/bin`.

pub mod board;
pub mod core;
pub mod half;
pub mod quarter;
pub mod kqk;

/// KRK controller sources in the fixed order used for published game identities.
/// FNV-1a hashes their concatenation with CRLF normalised to LF. This makes the
/// identity independent of checkout line endings. The measurement-only
/// `krk_multi` executable is outside this game-producing source set.
pub const SOURCE_FILES: [&str; 7] = [
    "src/lib.rs",
    "src/board.rs",
    "src/core.rs",
    "src/half.rs",
    "src/quarter.rs",
    "src/quarter/instructions.rs",
    "src/bin/krk_daniel.rs",
];

/// The digest of [`SOURCE_FILES`], in that order.
pub fn build_id() -> String {
    const SOURCES: [&str; 7] = [
        include_str!("lib.rs"),
        include_str!("board.rs"),
        include_str!("core.rs"),
        include_str!("half.rs"),
        include_str!("quarter.rs"),
        include_str!("quarter/instructions.rs"),
        include_str!("bin/krk_daniel.rs"),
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
