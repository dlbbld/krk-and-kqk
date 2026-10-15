//! The king-and-queen methods, grouped by piece set.
//!
//! `cage_knight`, `half`, and the incomplete `quarter` draft own independent rules.
//! `position` holds their shared KQK legality.
//! The KRK methods live under `krk`.

pub mod cage_knight;
pub mod geometry;
pub mod half;
pub mod position;
pub mod quarter;
