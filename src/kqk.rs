//! The king-and-queen methods, grouped by piece set.
//!
//! `cage_knight` and `half` own independent playing rules.
//! `position` holds their shared KQK legality.
//! The KRK methods live under `krk`.

pub mod cage_knight;
pub mod geometry;
pub mod half;
pub mod position;
pub mod quarter;
