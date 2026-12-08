//! The king-and-queen method, grouped by piece set.
//!
//! `knight_follow` owns the playing rules. `geometry` holds its rectangle and
//! final-confinement mechanics and `position` holds KQK legality.
//! The KRK methods live under `krk`.

pub mod geometry;
pub mod knight_follow;
pub mod position;
