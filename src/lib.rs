//! Six methods with independent playing rules, including the Knight Push development copy.
//! Methods are grouped by piece set under `krk` and `kqk`.
//! `board` contains material-neutral primitives, `core`
//! contains KRK legality, and `kqk::position` contains KQK legality. Executable
//! tools measure all allowed choices and replies without adding rules to any
//! method.

pub mod board;
pub mod core;
pub mod kqk;
pub mod krk;

/// Runtime source files in the fixed order used for the implementation identity.
pub const SOURCE_FILES: [&str; 22] = [
    "src/lib.rs",
    "src/board.rs",
    "src/core.rs",
    "src/krk.rs",
    "src/krk/half.rs",
    "src/krk/quarter.rs",
    "src/kqk.rs",
    "src/kqk/knight_approach.rs",
    "src/kqk/position.rs",
    "src/bin/support/measurement.rs",
    "src/bin/support/cli.rs",
    "src/bin/krk_daniel.rs",
    "src/bin/krk_multi.rs",
    "src/bin/kqk_daniel.rs",
    "src/krk/half_one_strip.rs",
    "src/bin/krk_one_strip_experiment.rs",
    "src/kqk/half.rs",
    "src/kqk/geometry.rs",
    "src/kqk/quarter.rs",
    "src/kqk/knight_push.rs",
    "src/kqk/knight_push/geometry.rs",
    "src/kqk/knight_push/position.rs",
];

/// FNV-1a over the complete implementation, with checkout line endings normalised.
pub fn build_id() -> String {
    const SOURCES: [&str; 22] = [
        include_str!("lib.rs"),
        include_str!("board.rs"),
        include_str!("core.rs"),
        include_str!("krk.rs"),
        include_str!("krk/half.rs"),
        include_str!("krk/quarter.rs"),
        include_str!("kqk.rs"),
        include_str!("kqk/knight_approach.rs"),
        include_str!("kqk/position.rs"),
        include_str!("bin/support/measurement.rs"),
        include_str!("bin/support/cli.rs"),
        include_str!("bin/krk_daniel.rs"),
        include_str!("bin/krk_multi.rs"),
        include_str!("bin/kqk_daniel.rs"),
        include_str!("krk/half_one_strip.rs"),
        include_str!("bin/krk_one_strip_experiment.rs"),
        include_str!("kqk/half.rs"),
        include_str!("kqk/geometry.rs"),
        include_str!("kqk/quarter.rs"),
        include_str!("kqk/knight_push.rs"),
        include_str!("kqk/knight_push/geometry.rs"),
        include_str!("kqk/knight_push/position.rs"),
    ];
    let mut hash: u64 = 0xcbf2_9ce4_8422_2325;
    for source in SOURCES {
        let bytes = source.as_bytes();
        for (index, &byte) in bytes.iter().enumerate() {
            if byte == b'\r' && bytes.get(index + 1) == Some(&b'\n') {
                continue;
            }
            hash ^= byte as u64;
            hash = hash.wrapping_mul(0x100_0000_01b3);
        }
    }
    format!("{hash:016x}")
}
