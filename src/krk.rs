//! The king-and-rook methods, grouped by piece set.
//!
//! `half` and `quarter` are the two human-playable KRK methods;
//! `half_one_strip` is an experimental variant of the half-board method and is
//! not a published method. The KQK method lives under `kqk`.

pub mod half;
pub mod half_one_strip;
pub mod quarter;
pub mod quarter_edge_opposition;
pub mod quarter_final_rank;
pub mod quarter_fixed_play;
pub mod quarter_half_finish;
pub mod quarter_opposition_mate;
pub mod quarter_rank_chase;
