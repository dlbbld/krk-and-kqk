//! Three independent mating methods, each linked to its playing instructions.
//! `board` contains material-neutral primitives, `core` contains KRK legality,
//! and `kqk::position` contains KQK legality. Executable tools measure all allowed
//! choices and replies without adding rules to any method.

pub mod board;
pub mod core;
pub mod half;
pub mod half_one_strip;
pub mod kqk;
pub mod quarter;

/// Runtime source files in the fixed order used for the implementation identity.
pub const SOURCE_FILES: [&str; 14] = [
    "src/lib.rs",
    "src/board.rs",
    "src/core.rs",
    "src/half.rs",
    "src/quarter.rs",
    "src/kqk.rs",
    "src/kqk/position.rs",
    "src/bin/support/measurement.rs",
    "src/bin/support/cli.rs",
    "src/bin/krk_daniel.rs",
    "src/bin/krk_multi.rs",
    "src/bin/kqk_daniel.rs",
    "src/half_one_strip.rs",
    "src/bin/krk_one_strip_experiment.rs",
];

/// FNV-1a over the complete implementation, with checkout line endings normalised.
pub fn build_id() -> String {
    const SOURCES: [&str; 14] = [
        include_str!("lib.rs"),
        include_str!("board.rs"),
        include_str!("core.rs"),
        include_str!("half.rs"),
        include_str!("quarter.rs"),
        include_str!("kqk.rs"),
        include_str!("kqk/position.rs"),
        include_str!("bin/support/measurement.rs"),
        include_str!("bin/support/cli.rs"),
        include_str!("bin/krk_daniel.rs"),
        include_str!("bin/krk_multi.rs"),
        include_str!("bin/kqk_daniel.rs"),
        include_str!("half_one_strip.rs"),
        include_str!("bin/krk_one_strip_experiment.rs"),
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
