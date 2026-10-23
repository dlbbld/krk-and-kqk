//! The king-and-queen methods, grouped by piece set.
//!
//! `knight_approach` and `half` own independent playing rules.
//! `position` holds their shared KQK legality.
//! The KRK methods live under `krk`.

pub mod geometry;
pub mod half;
pub mod knight_approach;
pub mod position;
pub mod quarter;
