//! The king-and-queen methods, grouped by piece set.
//!
//! Each method owns its playing rules. `knight_push` also owns private copies
//! of the geometry and legality helpers so its development is isolated.
//! `position` holds the other methods' shared KQK legality.
//! The KRK methods live under `krk`.

pub mod geometry;
pub mod half;
pub mod half_check;
pub mod half_opposition;
pub mod knight_follow;
pub mod knight_push;
pub mod position;
pub mod quarter;
