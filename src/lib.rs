//! King and rook against a lone king: the common code, and the two methods.
//!
//! Daniel's instruction of 2026-09-28: one repository, but **the two methods
//! must share no method code**.  The library therefore has four layers:
//!
//!   * [`board`]   — material-independent coordinates, adjacency, naming,
//!                   indexing and three-piece FEN formatting; also used by KQK.
//!   * [`core`]    — KRK attacks, legality, move generation and the exact DTM
//!                   table.  No rule of either KRK method lives here.
//!   * [`half`]    — the half-board method and nothing else.
//!   * [`quarter`] — the quarter-board method and nothing else.
//!
//! `half` and `quarter` both use `core`.  **Neither may use the other**, and
//! nothing in `core` may name either of them.  KQK uses only `board`, never the
//! KRK core or either KRK method.  A driver may dispatch among methods because
//! method selection is not method code.
//!
//! The command-line drivers, the audits, the report modes and `main` stay in
//! `src/bin/krk_daniel.rs`.

pub mod board;
pub mod core;
pub mod half;
pub mod quarter;

/// The controller source's own identity, stamped into every published game.
///
/// FNV-1a, 64-bit, over the source with LINE ENDINGS NORMALISED.  Hashing the
/// raw bytes made the published id depend on the checkout: a Windows clone
/// with `core.autocrlf=true` carries CRLF pairs and hashed to a different
/// value than the Git/LF content, so an artifact could not be reproduced from
/// the commit on another machine — which is the one thing this id exists to
/// do.  (Codex review 21, P2-2.)  Dropping every `\r` that precedes a `\n`
/// yields the canonical Git bytes.
///
/// **What it covers, and why it is a list.**  Until 2026-09-29 "the source"
/// was one file, `src/bin/krk_daniel.rs`, because the whole controller was in
/// it.  Splitting the methods apart moved most of that text into this library,
/// so the definition has to move with it or the id would stop identifying what
/// produced the game.  The files are hashed in the FIXED ORDER below, and
/// their concatenation is hashed as one byte stream: a fixed order is what
/// makes the id reproducible, and concatenating rather than combining
/// per-file digests keeps the computation the same one-pass FNV-1a that the
/// three independent implementations outside this binary already perform.
///
/// `src/bin/krk_multi.rs` is deliberately NOT covered.  This id authenticates
/// the controller that produced a published game, and every published game is
/// produced through `krk_daniel`; the multi-valued audit stamps no game.  When
/// that changes, this list changes with it.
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
