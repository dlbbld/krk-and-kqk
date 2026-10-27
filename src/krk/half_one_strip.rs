//! Experimental half-board rule: when the kings are two diagonal steps apart
//! and Black is on the perpendicular edge, move the rook between the kings
//! to switch to a depth-one cage. The held cage must have depth greater than one.
//! ZA1/ZB1, preparation, free initial axis selection and all other rules are retained.

use crate::core::{file_of, rank_of, rook_safe, white_moves};
use crate::krk::half::{self, Action, Axis, Play, Rule};

pub fn moves(play: Play, king: u8, rook: u8, black: u8) -> Vec<Action> {
    if play.quick_active() {
        return play.moves(king, rook, black);
    }
    let axes: Vec<_> = match play.axis() {
        Some(axis) => vec![axis],
        None => [Axis::Rank, Axis::File]
            .into_iter()
            .filter(|&axis| half::cage(king, rook, black, axis).is_some())
            .collect(),
    };
    if axes.is_empty() {
        return play.moves(king, rook, black);
    }
    let mut legal = Vec::new();
    white_moves(king, rook, black, &mut legal);
    let mut result = Vec::new();
    for axis in axes {
        let other = match axis {
            Axis::Rank => Axis::File,
            Axis::File => Axis::Rank,
        };
        let mut switches = Vec::new();
        let diagonal = (file_of(king) - file_of(black)).abs() == 2
            && (rank_of(king) - rank_of(black)).abs() == 2;
        let midpoint = crate::core::square_at(
            (file_of(king) + file_of(black)) / 2,
            (rank_of(king) + rank_of(black)) / 2,
        );
        if diagonal && half::cage(king, rook, black, axis).is_some_and(|(depth, _)| depth > 1) {
            for &(next_king, next_rook) in &legal {
                // Switch by sliding along the current cage wall. This excludes
                // a same-axis tightening move when the other cage already exists.
                let along_wall = match axis {
                    Axis::Rank => rank_of(next_rook) == rank_of(rook),
                    Axis::File => file_of(next_rook) == file_of(rook),
                };
                if next_king == king
                    && next_rook != rook
                    && next_rook == midpoint
                    && along_wall
                    && rook_safe(next_rook, black, king)
                    && half::cage(king, next_rook, black, other)
                        .is_some_and(|(depth, _)| depth == 1)
                {
                    switches.push(Action {
                        movement: (king, next_rook),
                        rule: if axis == Axis::Rank {
                            Rule::FR0
                        } else {
                            Rule::FF0
                        },
                        next_axis: Some(other),
                    });
                }
            }
        }
        let allowed = if switches.is_empty() {
            half::allowed_moves_with_switches(king, rook, black, Some(axis))
        } else {
            switches
        };
        for action in allowed {
            if !result.contains(&action) {
                result.push(action);
            }
        }
    }
    result
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::core::{corner_frame, square_at};

    #[test]
    fn switches_at_every_depth_in_all_board_symmetries() {
        for orientation in 0..8 {
            let transform = |sq| corner_frame(orientation, sq);
            for depth in 1..=6 {
                let rank = 7 - depth;
                let king = transform(square_at(5, rank - 1));
                let rook = transform(square_at(1, rank));
                let black = transform(square_at(7, rank + 1));
                let play = Play::new(king, rook, black);
                let actual = moves(play, king, rook, black);
                if depth == 1 {
                    assert_eq!(actual, play.moves(king, rook, black));
                } else {
                    assert_eq!(actual.len(), 1);
                    assert_eq!(actual[0].movement, (king, transform(square_at(6, rank))));
                    assert_ne!(actual[0].next_axis, play.axis());
                }
            }
        }
    }

    #[test]
    fn other_one_strip_switches_stay_optional() {
        let king = square_at(5, 2);
        let rook = square_at(1, 3);
        let black = square_at(7, 5);
        let play = Play::new(king, rook, black);
        let baseline = half::allowed_moves_with_switches(king, rook, black, play.axis());
        assert!(
            baseline
                .iter()
                .any(|action| action.next_axis == Some(Axis::File))
        );
        assert!(
            baseline
                .iter()
                .any(|action| action.next_axis == Some(Axis::Rank))
        );
        assert_eq!(moves(play, king, rook, black), baseline);
    }
}
