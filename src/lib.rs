//! Four verified development methods and an incomplete queen quarter-board draft.
//! Methods are grouped by piece set: `krk::half` and `krk::quarter`, and
//! `kqk::cage_knight`, `kqk::half`, and the incomplete `kqk::quarter` draft. `board` contains material-neutral primitives, `core`
//! contains KRK legality, and `kqk::position` contains KQK legality. Executable
//! tools measure all allowed choices and replies without adding rules to any
//! method.

pub mod board;
pub mod core;
pub mod kqk;
pub mod krk;

/// Runtime source files in the fixed order used for the implementation identity.
pub const SOURCE_FILES: [&str; 19] = [
    "src/lib.rs",
    "src/board.rs",
    "src/core.rs",
    "src/krk.rs",
    "src/krk/half.rs",
    "src/krk/quarter.rs",
    "src/kqk.rs",
    "src/kqk/cage_knight.rs",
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
];

/// FNV-1a over the complete implementation, with checkout line endings normalised.
pub fn build_id() -> String {
    const SOURCES: [&str; 19] = [
        include_str!("lib.rs"),
        include_str!("board.rs"),
        include_str!("core.rs"),
        include_str!("krk.rs"),
        include_str!("krk/half.rs"),
        include_str!("krk/quarter.rs"),
        include_str!("kqk.rs"),
        include_str!("kqk/cage_knight.rs"),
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
