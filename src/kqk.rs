//! The king-and-queen methods, grouped by piece set.
//!
//! `cage_knight` and the development `half` controller own independent rules.
//! `position` holds their shared KQK legality.
//! The KRK methods live under `krk`.

pub mod cage_knight;
pub mod half;
pub mod position;
